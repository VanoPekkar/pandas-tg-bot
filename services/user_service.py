from sqlalchemy import select
from database.models import User
from database.base import get_session
from services.curriculum_service import get_module_for_lesson_index

async def get_or_create_user(telegram_id: int, full_name: str, username: str):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(id=telegram_id, full_name=full_name, username=username)
            session.add(user)
            await session.commit()
            await session.refresh(user)
        return user

async def get_user_progress(telegram_id: int):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        return user

async def get_leaderboard(limit: int = 10):
    async for session in get_session():
        result = await session.execute(
            select(User).order_by(User.points.desc()).limit(limit)
        )
        users = result.scalars().all()
        return users
        
async def update_user_progress(telegram_id: int, points: int = 0, next_lesson: bool = False):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.points += points
            if next_lesson:
                user.current_lesson_index += 1
                # Update module index based on new lesson position
                module_index = get_module_for_lesson_index(user.current_lesson_index)
                if module_index is not None:
                    user.current_module_index = module_index
            await session.commit()
            return user
        return None
