# Pandas Telegram Bot - Copilot Instructions

## Project Overview
An educational Telegram bot teaching advanced Pandas concepts through interactive lessons and quizzes. Built with **aiogram 3.x** (async), **SQLAlchemy 2.0** (async), and **Redis** for FSM storage.

## Architecture

### Core Components
- **bot.py** - Entry point: initializes Bot, Dispatcher, Redis storage, includes routers, and initializes achievements
- **handlers/** - Message/callback handlers organized by feature
  - `common.py` - /start, profile, and leaderboard commands
  - `quiz.py` - Lesson delivery, quiz checking, achievement notifications
- **services/** - Business logic layer
  - `user_service.py` - User CRUD, progress updates, leaderboard queries
  - `curriculum_service.py` - Lesson access, module/lesson index mapping
  - `achievement_service.py` - Achievement definitions, awarding logic
- **keyboards/** - aiogram keyboard builders (Reply and Inline keyboards)
- **database/** - SQLAlchemy async models and session management
- **data/curriculum.py** - Static lesson content (7 modules, 29 lessons total)

### Data Flow
1. User triggers handler → Handler calls service → Service queries DB via `async_session`
2. Curriculum is static: `CURRICULUM` list → flattened to `ALL_LESSONS` with `module_index` at module load
3. User progress tracked by `current_lesson_index` and `current_module_index` in User model
4. After each answer, achievements are checked and awarded automatically

## Key Patterns

### Async Database Sessions
Always use the generator pattern for sessions:
```python
async for session in get_session():
    result = await session.execute(select(User).where(...))
    user = result.scalar_one_or_none()
```

### Handler Registration
Handlers use aiogram's Router pattern. Register routers in `bot.py`:
```python
dp.include_router(common.router)  # Order matters for handler priority
dp.include_router(quiz.router)
```

### Callback Data Convention
Quiz answers use format: `ans_{lesson_index}_{option_index}` - parse with `callback.data.split("_")`

### Keyboard Builders
Use `ReplyKeyboardBuilder` for persistent menus, `InlineKeyboardBuilder` for inline buttons:
```python
builder = InlineKeyboardBuilder()
builder.button(text="Option", callback_data="action_id")
builder.adjust(1)  # Buttons per row
```

### Achievement System
Achievements are defined in `services/achievement_service.py` with condition lambdas:
```python
{"name": "🎯 Name", "condition": lambda u: u.current_lesson_index >= 5}
```
- Achievements are initialized in DB on startup via `init_achievements()`
- Checked after each quiz answer via `check_and_award_achievements()`
- Bonus points awarded automatically when earned

## Adding New Features

### New Handler
1. Create router in `handlers/your_feature.py`: `router = Router()`
2. Define handlers with decorators: `@router.message(F.text == "...")`
3. Include in `bot.py`: `dp.include_router(your_feature.router)`

### New Lesson
Add to appropriate module in `CURRICULUM` in [data/curriculum.py](data/curriculum.py):
```python
{
    "title": "Lesson Title",
    "content": "Lesson content text",
    "quiz": {
        "question": "Question?",
        "options": ["A", "B", "C", "D"],
        "correct_option_id": 0,  # Zero-indexed
        "explanation": "Why this is correct"
    }
}
```

### New Achievement
Add to `ACHIEVEMENTS` list in `services/achievement_service.py`:
```python
{"name": "🏅 Name", "description": "Description", "points_reward": 10, "condition": lambda u: ...}
```

### New Database Model
1. Define in `database/models.py` extending `Base`
2. Tables auto-created on startup via `Base.metadata.create_all`

## Curriculum Structure
7 comprehensive modules on advanced Pandas:
1. Architecture (Series, DataFrame, BlockManager, CoW, indexing) - 5 lessons
2. Memory optimization (downcasting, category, chunking) - 5 lessons
3. Vectorization (loops, apply, groupby, transform) - 5 lessons
4. Advanced operations (merge, join, reshape, time series) - 5 lessons
5. Best practices (chaining, query/eval, antipatterns) - 5 lessons
6. Profiling & debugging (timing, memory, bottlenecks) - 4 lessons
7. Ecosystem (NumPy, Dask, Polars, PyArrow) - 5 lessons

## Environment Setup
Required environment variables (`.env`):
- `BOT_TOKEN` - Telegram bot token from @BotFather
- `REDIS_URL` - Redis connection (default: `redis://localhost:6379/0`)
- `DATABASE_URL` - Async DB URL (default: `sqlite+aiosqlite:///./bot_database.db`)

## Running the Bot
```bash
pip install -r requirements.txt
python bot.py
```
Requires Redis running for FSM state persistence.

## Language Note
Bot UI is in **Russian**. Button texts and messages use Russian strings (e.g., "📚 Обучение", "👤 Профиль", "🏆 Рейтинг").
