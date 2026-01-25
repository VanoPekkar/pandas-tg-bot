# Pandas Telegram Bot

Образовательный бот для изучения продвинутых концепций Pandas. Создан в рамках пед. практики ИТМО (роль - образовательный архитектор).

## 🚀 Попробовать

Бот развёрнут на Railway и доступен в Telegram: **[@pandaslearnbot_itmo_bot](https://t.me/pandaslearnbot_itmo_bot)**

## 📚 Возможности

- **7 модулей, 34 урока** по продвинутому Pandas
- **Параллельное изучение** — можно проходить модули в любом порядке
- **Система достижений** и рейтинг лучших учеников
- **Интерактивные квизы** с объяснениями

## 🏗 Архитектура

```
├── bot.py                 # Точка входа: инициализация бота, Redis, роутеров
├── config.py              # Загрузка переменных окружения
├── handlers/
│   ├── common.py          # /start, профиль, рейтинг
│   └── quiz.py            # Выбор модулей, уроки, проверка ответов
├── services/
│   ├── user_service.py    # CRUD пользователей, прогресс
│   ├── curriculum_service.py  # Доступ к контенту уроков
│   └── achievement_service.py # Система достижений
├── keyboards/
│   └── menu.py            # Reply и Inline клавиатуры
├── database/
│   ├── base.py            # Async SQLAlchemy сессии
│   └── models.py          # User, Achievement, UserAchievement
└── data/
    └── curriculum.py      # Контент курса (7 модулей)
```

**Стек:** aiogram 3.x (async), SQLAlchemy 2.0 (async), Redis (FSM), SQLite
