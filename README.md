# 🧠 NN Learn Bot — Telegram-бот для изучения нейронных сетей

Telegram-бот, который помогает новичкам разобраться в нейронных сетях:
структурированные уроки, глоссарий, викторина и подборка ресурсов.
Прогресс пользователя сохраняется в локальной SQLite-базе.

## ✨ Возможности

- 📚 **15 уроков** — от перцептрона до трансформеров
- 📖 **Глоссарий** — основные термины с понятными определениями
- 🧠 **Викторина** — 10 вопросов с пояснениями к каждому ответу
- 🔗 **Ресурсы** — курсы, книги, фреймворки, каналы
- 📊 **Прогресс** — отметки пройденных уроков и лучший результат викторины

## 🛠 Стек

- Python 3.10+
- [aiogram 3.x](https://aiogram.dev/) — современный async-фреймворк для Telegram
- SQLite через [aiosqlite](https://github.com/omnilib/aiosqlite)
- python-dotenv

## 🚀 Запуск

### 1. Получите токен бота

Напишите [@BotFather](https://t.me/BotFather) в Telegram, выполните `/newbot` и
получите токен вида `123456789:AAA...`.

### 2. Установите зависимости

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Настройте переменные окружения

```bash
cp .env.example .env
# Откройте .env и подставьте ваш BOT_TOKEN
```

### 4. Запустите бота

```bash
python bot.py
```

В Telegram отправьте боту `/start` — должно появиться приветствие и меню.

## 📁 Структура проекта

```
.
├── bot.py                  # Точка входа
├── config.py               # Загрузка переменных окружения
├── requirements.txt
├── .env.example
├── data/                   # Контент бота
│   ├── lessons.py          # Уроки
│   ├── glossary.py         # Глоссарий
│   ├── quiz.py             # Викторина
│   └── resources.py        # Полезные ссылки
├── db/
│   └── database.py         # Слой работы с SQLite
├── handlers/               # Хендлеры aiogram
│   ├── common.py           # /start, /help, /progress, /about
│   ├── lessons.py
│   ├── glossary.py
│   ├── quiz.py
│   └── resources.py
└── keyboards/
    ├── reply.py            # Главное меню (reply-кнопки)
    └── inline.py           # Инлайн-клавиатуры
```

## 🧩 Как добавить свой урок

Откройте `data/lessons.py` и добавьте в список `LESSONS` новый объект `Lesson`:

```python
Lesson(
    id=16,
    title="Моя новая тема",
    content="<b>Текст урока</b> с поддержкой HTML-тегов...",
),
```

Поддерживаются HTML-теги: `<b>`, `<i>`, `<code>`, `<pre>`.

## 🧠 Как добавить вопрос в викторину

В `data/quiz.py`, в список `QUESTIONS`:

```python
Question(
    text="Ваш вопрос?",
    options=["Вариант 1", "Вариант 2", "Вариант 3", "Вариант 4"],
    correct_index=2,           # индекс правильного ответа (0-based)
    explanation="Почему именно так.",
),
```

## 📜 Лицензия

MIT — используйте свободно для обучения и своих проектов.
