from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from keyboards.menu import get_main_menu
from services.user_service import get_or_create_user, get_user_progress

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
        await message.answer(
            f"👤 <b>Профиль:</b> {user.full_name}\n"
            f"🏆 <b>Очки:</b> {user.points}\n"
            f"📚 <b>Текущий урок:</b> {user.current_lesson_index + 1}"
        )
    else:
        await message.answer("Профиль не найден. Нажмите /start")
