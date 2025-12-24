from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu():
    builder = ReplyKeyboardBuilder()
    builder.button(text="📚 Обучение")
    builder.button(text="👤 Профиль")
    builder.button(text="🏆 Рейтинг")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_quiz_keyboard(options: list, lesson_index: int):
    builder = InlineKeyboardBuilder()
    for i, option in enumerate(options):
        builder.button(text=option, callback_data=f"ans_{lesson_index}_{i}")
    builder.adjust(1)
    return builder.as_markup()

def get_continue_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Далее ➡️", callback_data="next_lesson")
    return builder.as_markup()
