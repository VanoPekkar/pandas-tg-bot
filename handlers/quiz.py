from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from services.user_service import get_user_progress, update_user_progress, set_current_module
from services.curriculum_service import get_lesson_by_module_and_index, get_all_modules, get_lessons_in_module
from services.achievement_service import check_and_award_achievements
from keyboards.menu import get_quiz_keyboard, get_continue_keyboard, get_modules_keyboard, get_back_to_modules_keyboard

router = Router()

@router.message(F.text == "📚 Модули")
async def show_modules(message: Message):
    user = await get_user_progress(message.from_user.id)
    if not user:
        await message.answer("Пожалуйста, нажмите /start")
        return
    
    modules = get_all_modules()
    progress = user.module_progress or {}
    
    await message.answer(
        "📚 <b>Выберите модуль для изучения:</b>\n\n"
        "Вы можете изучать модули в любом порядке!",
        reply_markup=get_modules_keyboard(modules, progress)
    )

@router.callback_query(F.data.startswith("module_"))
async def select_module(callback: CallbackQuery):
    module_index = int(callback.data.split("_")[1])
    user = await get_user_progress(callback.from_user.id)
    
    if not user:
        await callback.answer("Пожалуйста, нажмите /start")
        return
    
    # Save current module
    await set_current_module(callback.from_user.id, module_index)
    
    # Get lesson progress for this module
    progress = user.module_progress or {}
    lesson_index = progress.get(str(module_index), 0)
    
    total_in_module = get_lessons_in_module(module_index)
    
    if lesson_index >= total_in_module:
        await callback.message.edit_text(
            f"✅ <b>Вы уже прошли все уроки в этом модуле!</b>\n\n"
            f"Выберите другой модуль для изучения.",
            reply_markup=get_back_to_modules_keyboard()
        )
        await callback.answer()
        return
    
    lesson = get_lesson_by_module_and_index(module_index, lesson_index)
    if not lesson:
        await callback.answer("Урок не найден")
        return
    
    await send_lesson(callback.message, lesson, module_index, lesson_index, edit=True)
    await callback.answer()

async def send_lesson(message: Message, lesson: dict, module_index: int, lesson_index: int, edit: bool = False):
    total_in_module = get_lessons_in_module(module_index)
    
    text = (
        f"<b>📖 {lesson['module_title']}</b>\n"
        f"<i>Урок {lesson_index + 1} из {total_in_module}</i>\n\n"
        f"📌 <b>{lesson['title']}</b>\n\n"
        f"{lesson['content']}\n\n"
        f"❓ <b>Вопрос:</b>\n{lesson['quiz']['question']}"
    )
    
    if edit:
        await message.edit_text(
            text,
            reply_markup=get_quiz_keyboard(lesson['quiz']['options'], module_index, lesson_index)
        )
    else:
        await message.answer(
            text,
            reply_markup=get_quiz_keyboard(lesson['quiz']['options'], module_index, lesson_index)
        )

@router.callback_query(F.data.startswith("ans_"))
async def check_answer(callback: CallbackQuery):
    # data format: ans_{module_index}_{lesson_index}_{option_index}
    parts = callback.data.split("_")
    module_index = int(parts[1])
    lesson_index = int(parts[2])
    option_index = int(parts[3])

    lesson = get_lesson_by_module_and_index(module_index, lesson_index)
    if not lesson:
        await callback.answer("Урок не найден")
        return

    correct_id = lesson['quiz']['correct_option_id']
    
    if option_index == correct_id:
        await update_user_progress(callback.from_user.id, module_index, points=10, next_lesson=True)
        response_text = f"✅ <b>Правильно!</b>\n\n{lesson['quiz']['explanation']}\n\n+10 очков"
    else:
        await update_user_progress(callback.from_user.id, module_index, points=0, next_lesson=True)
        response_text = f"❌ <b>Неправильно.</b>\n\n{lesson['quiz']['explanation']}\n\n0 очков"
    
    # Check for new achievements
    new_achievements = await check_and_award_achievements(callback.from_user.id)
    if new_achievements:
        achievements_text = "\n\n🎉 <b>Новые достижения:</b>\n" + "\n".join(
            [f"🏅 {a.name} (+{a.points_reward} очков)" for a in new_achievements]
        )
        response_text += achievements_text
    
    await callback.message.edit_text(
        response_text,
        reply_markup=get_continue_keyboard(module_index)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("next_"))
async def next_lesson_handler(callback: CallbackQuery):
    # data format: next_{module_index}
    module_index = int(callback.data.split("_")[1])
    user = await get_user_progress(callback.from_user.id)
    
    progress = user.module_progress or {}
    lesson_index = progress.get(str(module_index), 0)
    
    total_in_module = get_lessons_in_module(module_index)
    
    if lesson_index >= total_in_module:
        await callback.message.edit_text(
            f"🎉 <b>Поздравляем!</b>\n\n"
            f"Вы завершили этот модуль!\n"
            f"Выберите следующий модуль для изучения.",
            reply_markup=get_back_to_modules_keyboard()
        )
        await callback.answer()
        return
    
    lesson = get_lesson_by_module_and_index(module_index, lesson_index)
    if not lesson:
        await callback.answer("Урок не найден")
        return

    await send_lesson(callback.message, lesson, module_index, lesson_index, edit=True)
    await callback.answer()

@router.callback_query(F.data == "back_to_modules")
async def back_to_modules(callback: CallbackQuery):
    user = await get_user_progress(callback.from_user.id)
    if not user:
        await callback.answer("Пожалуйста, нажмите /start")
        return
    
    modules = get_all_modules()
    progress = user.module_progress or {}
    
    await callback.message.edit_text(
        "📚 <b>Выберите модуль для изучения:</b>\n\n"
        "Вы можете изучать модули в любом порядке!",
        reply_markup=get_modules_keyboard(modules, progress)
    )
    await callback.answer()
