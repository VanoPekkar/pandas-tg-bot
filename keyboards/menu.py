from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

def get_main_menu():
    builder = ReplyKeyboardBuilder()
    builder.button(text="📚 Модули")
    builder.button(text="👤 Профиль")
    builder.button(text="🏆 Рейтинг")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def get_modules_keyboard(modules: list, user_progress: dict = None):
    """Generate keyboard with all modules and their progress."""
    builder = InlineKeyboardBuilder()
    for module_idx, title, total_lessons in modules:
        completed = user_progress.get(str(module_idx), 0) if user_progress else 0
        status = "✅" if completed >= total_lessons else f"({completed}/{total_lessons})"
        # Shorten title for button
        short_title = title.split(". ", 1)[1] if ". " in title else title
        if len(short_title) > 25:
            short_title = short_title[:22] + "..."
        builder.button(
            text=f"{status} {short_title}",
            callback_data=f"module_{module_idx}"
        )
    builder.adjust(1)
    return builder.as_markup()

def get_quiz_keyboard(options: list, module_index: int, lesson_index: int):
    builder = InlineKeyboardBuilder()
    for i, option in enumerate(options):
        builder.button(text=option, callback_data=f"ans_{module_index}_{lesson_index}_{i}")
    builder.adjust(1)
    return builder.as_markup()

def get_continue_keyboard(module_index: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="Далее ➡️", callback_data=f"next_{module_index}")
    builder.button(text="📚 К модулям", callback_data="back_to_modules")
    builder.adjust(2)
    return builder.as_markup()

def get_back_to_modules_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📚 К модулям", callback_data="back_to_modules")
    return builder.as_markup()
