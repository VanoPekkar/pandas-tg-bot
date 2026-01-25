from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from keyboards.menu import get_main_menu
from services.user_service import get_or_create_user, get_user_progress, get_leaderboard
from services.achievement_service import get_user_achievements
from services.curriculum_service import get_total_lessons

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await get_or_create_user(
        telegram_id=message.from_user.id,
        full_name=message.from_user.full_name,
        username=message.from_user.username
    )
    await message.answer(
        "Привет! Я бот для углубленного изучения Pandas. 🐼\n"
        "Здесь ты научишься писать эффективный и быстрый код.\n"
        "Выбери действие в меню:",
        reply_markup=get_main_menu()
    )

@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message):
    user = await get_user_progress(message.from_user.id)
    if user:
        total_lessons = get_total_lessons()
        progress_percent = int((user.current_lesson_index / total_lessons) * 100) if total_lessons > 0 else 0
        
        # Get user achievements
        achievements = await get_user_achievements(message.from_user.id)
        achievements_text = ""
        if achievements:
            achievements_text = "\n\n🎖 <b>Достижения:</b>\n" + "\n".join(
                [f"• {a.achievement.name}" for a in achievements]
            )
        
        await message.answer(
            f"👤 <b>Профиль:</b> {user.full_name}\n"
            f"🏆 <b>Очки:</b> {user.points}\n"
            f"📚 <b>Прогресс:</b> {user.current_lesson_index}/{total_lessons} ({progress_percent}%)\n"
            f"📖 <b>Модуль:</b> {user.current_module_index + 1}"
            f"{achievements_text}"
        )
    else:
        await message.answer("Профиль не найден. Нажмите /start")


@router.message(F.text == "🏆 Рейтинг")
async def show_leaderboard(message: Message):
    users = await get_leaderboard(limit=10)
    
    if not users:
        await message.answer("Рейтинг пока пуст.")
        return
    
    leaderboard_text = "🏆 <b>Топ-10 учеников:</b>\n\n"
    medals = ["🥇", "🥈", "🥉"]
    
    for i, user in enumerate(users):
        medal = medals[i] if i < 3 else f"{i + 1}."
        name = user.full_name or user.username or f"User {user.id}"
        leaderboard_text += f"{medal} {name} — {user.points} очков\n"
    
    await message.answer(leaderboard_text)
