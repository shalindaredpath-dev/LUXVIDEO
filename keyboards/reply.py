"""Reply-клавиатура главного меню."""
from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

# Тексты кнопок — используются и в клавиатуре, и в фильтрах хендлеров
BTN_LESSONS = "📚 Уроки"
BTN_GLOSSARY = "📖 Глоссарий"
BTN_QUIZ = "🧠 Викторина"
BTN_RESOURCES = "🔗 Ресурсы"
BTN_PROGRESS = "📊 Прогресс"
BTN_ABOUT = "ℹ️ О боте"


def main_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_LESSONS), KeyboardButton(text=BTN_QUIZ)],
            [KeyboardButton(text=BTN_GLOSSARY), KeyboardButton(text=BTN_RESOURCES)],
            [KeyboardButton(text=BTN_PROGRESS), KeyboardButton(text=BTN_ABOUT)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите раздел...",
    )
