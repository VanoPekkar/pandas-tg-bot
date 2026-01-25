from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.models import User, UserAchievement
from database.base import get_session
from services.curriculum_service import get_lessons_in_module

async def get_or_create_user(telegram_id: int, full_name: str, username: str):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(id=telegram_id, full_name=full_name, username=username, module_progress={})
            session.add(user)
            await session.commit()
            await session.refresh(user)
        # Migrate old users without module_progress
        elif user.module_progress is None:
            user.module_progress = {}
            await session.commit()
        return user

async def get_user_progress(telegram_id: int):
    async for session in get_session():
        result = await session.execute(
            select(User)
            .where(User.id == telegram_id)
            .options(selectinload(User.achievements).selectinload(UserAchievement.achievement))
        )
        user = result.scalar_one_or_none()
        return user

async def get_leaderboard(limit: int = 10):
    async for session in get_session():
        result = await session.execute(
            select(User).order_by(User.points.desc()).limit(limit)
        )
        users = result.scalars().all()
        return users
        
async def update_user_progress(telegram_id: int, module_index: int, points: int = 0, next_lesson: bool = False):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.points += points
            if next_lesson:
                # Update progress for specific module
                if user.module_progress is None:
                    user.module_progress = {}
                
                current_lesson = user.module_progress.get(str(module_index), 0)
                total_in_module = get_lessons_in_module(module_index)
                
                if current_lesson < total_in_module:
                    user.module_progress = {**user.module_progress, str(module_index): current_lesson + 1}
                
            await session.commit()
            return user
        return None

async def set_current_module(telegram_id: int, module_index: int):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.current_module_index = module_index
            await session.commit()
            return user
        return None
        return None
