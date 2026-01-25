from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from services.user_service import get_user_progress, update_user_progress
from services.curriculum_service import get_lesson_by_index, get_total_lessons
from services.achievement_service import check_and_award_achievements
from keyboards.menu import get_quiz_keyboard, get_continue_keyboard

router = Router()

@router.message(F.text == "📚 Обучение")
async def start_learning(message: Message):
    user = await get_user_progress(message.from_user.id)
    if not user:
        await message.answer("Пожалуйста, нажмите /start")
        return

    lesson_index = user.current_lesson_index
    lesson = get_lesson_by_index(lesson_index)

    if not lesson:
        await message.answer("Поздравляем! Вы прошли весь курс! 🎓")
        return

    await send_lesson(message, lesson, lesson_index)

async def send_lesson(message: Message, lesson: dict, index: int):
    text = (
        f"<b>Модуль: {lesson['module_title']}</b>\n\n"
        f"📌 <b>Тема: {lesson['title']}</b>\n\n"
        f"{lesson['content']}\n\n"
        f"❓ <b>Вопрос:</b>\n{lesson['quiz']['question']}"
    )
    await message.answer(
        text,
        reply_markup=get_quiz_keyboard(lesson['quiz']['options'], index)
    )

@router.callback_query(F.data.startswith("ans_"))
async def check_answer(callback: CallbackQuery):
    # data format: ans_{lesson_index}_{option_index}
    parts = callback.data.split("_")
    lesson_index = int(parts[1])
    option_index = int(parts[2])

    lesson = get_lesson_by_index(lesson_index)
    if not lesson:
        await callback.answer("Урок не найден")
        return

    correct_id = lesson['quiz']['correct_option_id']
    
    if option_index == correct_id:
        await update_user_progress(callback.from_user.id, points=10, next_lesson=True)
        response_text = f"✅ <b>Правильно!</b>\n\n{lesson['quiz']['explanation']}\n\n+10 очков"
    else:
        await update_user_progress(callback.from_user.id, points=0, next_lesson=True)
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
        reply_markup=get_continue_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "next_lesson")
async def next_lesson_handler(callback: CallbackQuery):
    user = await get_user_progress(callback.from_user.id)
    lesson_index = user.current_lesson_index
    lesson = get_lesson_by_index(lesson_index)

    if not lesson:
        await callback.message.answer("Поздравляем! Вы прошли весь курс! 🎓")
        await callback.answer()
        return

    await send_lesson(callback.message, lesson, lesson_index)
    await callback.answer()
