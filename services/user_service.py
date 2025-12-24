from sqlalchemy import select
from database.models import User
from database.base import get_session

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
        
async def update_user_progress(telegram_id: int, points: int = 0, next_lesson: bool = False):
    async for session in get_session():
        result = await session.execute(select(User).where(User.id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.points += points
            if next_lesson:
                # Logic to advance lesson/module would go here
                # For simplicity, just increment lesson index
                user.current_lesson_index += 1
            await session.commit()
