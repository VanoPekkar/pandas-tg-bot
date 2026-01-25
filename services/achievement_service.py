from sqlalchemy import select
from database.models import Achievement, UserAchievement, User
from database.base import get_session

# Achievement definitions
ACHIEVEMENTS = [
    {"name": "🎯 Первые шаги", "description": "Пройти первый урок", "points_reward": 5, "condition": lambda u: u.get_total_completed_lessons() >= 1},
    {"name": "📚 Начинающий", "description": "Пройти 5 уроков", "points_reward": 15, "condition": lambda u: u.get_total_completed_lessons() >= 5},
    {"name": "🔥 На полпути", "description": "Пройти 15 уроков", "points_reward": 25, "condition": lambda u: u.get_total_completed_lessons() >= 15},
    {"name": "🏆 Мастер Pandas", "description": "Пройти все 34 урока", "points_reward": 50, "condition": lambda u: u.get_total_completed_lessons() >= 34},
    {"name": "💯 Отличник", "description": "Набрать 100 очков", "points_reward": 10, "condition": lambda u: u.points >= 100},
    {"name": "🌟 Эксперт", "description": "Набрать 300 очков", "points_reward": 30, "condition": lambda u: u.points >= 300},
]


async def init_achievements():
    """Initialize achievements in database on startup."""
    async for session in get_session():
        for ach_data in ACHIEVEMENTS:
            result = await session.execute(
                select(Achievement).where(Achievement.name == ach_data["name"])
            )
            if not result.scalar_one_or_none():
                achievement = Achievement(
                    name=ach_data["name"],
                    description=ach_data["description"],
                    points_reward=ach_data["points_reward"]
                )
                session.add(achievement)
        await session.commit()


async def get_user_achievements(telegram_id: int):
    """Get all achievements for a user."""
    async for session in get_session():
        result = await session.execute(
            select(UserAchievement)
            .where(UserAchievement.user_id == telegram_id)
            .join(Achievement)
        )
        return result.scalars().all()


async def check_and_award_achievements(telegram_id: int) -> list[Achievement]:
    """Check if user qualifies for new achievements and award them."""
    awarded = []
    
    async for session in get_session():
        # Get user
        user_result = await session.execute(select(User).where(User.id == telegram_id))
        user = user_result.scalar_one_or_none()
        if not user:
            return awarded
        
        # Get already earned achievements
        earned_result = await session.execute(
            select(UserAchievement.achievement_id).where(UserAchievement.user_id == telegram_id)
        )
        earned_ids = set(row[0] for row in earned_result.all())
        
        # Check each achievement
        for ach_data in ACHIEVEMENTS:
            # Get achievement from DB
            ach_result = await session.execute(
                select(Achievement).where(Achievement.name == ach_data["name"])
            )
            achievement = ach_result.scalar_one_or_none()
            
            if achievement and achievement.id not in earned_ids:
                # Check condition
                if ach_data["condition"](user):
                    # Award achievement
                    user_achievement = UserAchievement(
                        user_id=telegram_id,
                        achievement_id=achievement.id
                    )
                    session.add(user_achievement)
                    
                    # Add bonus points
                    user.points += achievement.points_reward
                    
                    awarded.append(achievement)
        
        await session.commit()
    
    return awarded
