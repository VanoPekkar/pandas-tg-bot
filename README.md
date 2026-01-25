# Pandas Telegram Bot

Образовательный бот для изучения продвинутых концепций Pandas.

## Локальный запуск

1. Создай бота через [@BotFather](https://t.me/BotFather)
2. Скопируй токен
3. Создай файл `.env`:
   ```
   BOT_TOKEN=твой_токен
   REDIS_URL=redis://localhost:6379/0
   DATABASE_URL=sqlite+aiosqlite:///./bot_database.db
   ```
4. Запусти Redis: `docker run -d -p 6379:6379 redis`
5. Установи зависимости: `pip install -r requirements.txt`
6. Запусти бота: `python bot.py`

## Деплой на Railway

1. Загрузи проект на GitHub
2. Зайди на [railway.app](https://railway.app) и создай проект из GitHub
3. Добавь сервис **Redis** (кнопка "+ New" → Database → Redis)
4. В настройках проекта добавь переменные:
   - `BOT_TOKEN` = токен от BotFather
   - `REDIS_URL` = скопируй из Redis-сервиса (Railway Variables → REDIS_URL)
5. Деплой произойдет автоматически

## Структура курса

- 7 модулей, 34 урока по продвинутому Pandas
- Система достижений и рейтинг
- Интерактивные квизы
