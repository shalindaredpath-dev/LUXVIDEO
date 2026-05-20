"""Инлайн-клавиатуры для уроков, глоссария, викторины."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from data.glossary import GLOSSARY
from data.lessons import LESSONS

# ---------- Префиксы callback_data ----------
CB_LESSON = "lsn:"          # lsn:<id>
CB_LESSON_DONE = "lsndone:"  # lsndone:<id>
CB_LESSONS_LIST = "lsn_list"
CB_GLOSSARY_TERM = "glo:"   # glo:<index>
CB_GLOSSARY_LIST = "glo_list"
CB_QUIZ_START = "quiz_start"
CB_QUIZ_ANSWER = "qa:"      # qa:<question_idx>:<answer_idx>
CB_CHECK_SUB = "check_sub"  # «Я подписался» — повторная проверка


def subscription_kb(invite_url: str) -> InlineKeyboardMarkup:
    """Клавиатура gate-сообщения: подписаться и проверить подписку."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Подписаться на канал", url=invite_url)],
            [InlineKeyboardButton(text="✅ Я подписался", callback_data=CB_CHECK_SUB)],
        ]
    )


def lessons_list_kb(completed: set[int]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for lesson in LESSONS:
        mark = "✅" if lesson.id in completed else "▫️"
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{mark} {lesson.id}. {lesson.title}",
                    callback_data=f"{CB_LESSON}{lesson.id}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def lesson_view_kb(lesson_id: int, total: int) -> InlineKeyboardMarkup:
    nav: list[InlineKeyboardButton] = []
    if lesson_id > 1:
        nav.append(
            InlineKeyboardButton(
                text="⬅️ Предыдущий",
                callback_data=f"{CB_LESSON}{lesson_id - 1}",
            )
        )
    nav.append(
        InlineKeyboardButton(
            text="✅ Прочитано",
            callback_data=f"{CB_LESSON_DONE}{lesson_id}",
        )
    )
    if lesson_id < total:
        nav.append(
            InlineKeyboardButton(
                text="Следующий ➡️",
                callback_data=f"{CB_LESSON}{lesson_id + 1}",
            )
        )

    rows = [nav, [InlineKeyboardButton(text="📚 К списку уроков", callback_data=CB_LESSONS_LIST)]]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def glossary_list_kb() -> InlineKeyboardMarkup:
    """Двухколоночный список терминов."""
    terms = list(GLOSSARY.keys())
    rows: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(terms), 2):
        row = [
            InlineKeyboardButton(
                text=terms[i],
                callback_data=f"{CB_GLOSSARY_TERM}{i}",
            )
        ]
        if i + 1 < len(terms):
            row.append(
                InlineKeyboardButton(
                    text=terms[i + 1],
                    callback_data=f"{CB_GLOSSARY_TERM}{i + 1}",
                )
            )
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def glossary_term_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📖 К списку терминов", callback_data=CB_GLOSSARY_LIST)]
        ]
    )


def quiz_start_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Начать викторину", callback_data=CB_QUIZ_START)]
        ]
    )


def quiz_answer_kb(question_idx: int, options: list[str]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=option,
                callback_data=f"{CB_QUIZ_ANSWER}{question_idx}:{i}",
            )
        ]
        for i, option in enumerate(options)
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
