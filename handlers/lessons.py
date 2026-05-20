"""Хендлеры раздела «Уроки»."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from data.lessons import LESSONS, get_lesson
from db.database import Database
from keyboards.inline import (
    CB_LESSON,
    CB_LESSON_DONE,
    CB_LESSONS_LIST,
    lesson_view_kb,
    lessons_list_kb,
)
from keyboards.reply import BTN_LESSONS

router = Router(name="lessons")


async def _send_lessons_list(message: Message, db: Database) -> None:
    user_id = message.from_user.id if message.from_user else 0
    completed = await db.get_completed_lessons(user_id)
    await message.answer(
        "📚 <b>Список уроков</b>\nВыбери урок, чтобы начать:",
        reply_markup=lessons_list_kb(completed),
    )


@router.message(F.text == BTN_LESSONS)
@router.message(Command("lessons"))
async def show_lessons(message: Message, db: Database) -> None:
    await _send_lessons_list(message, db)


@router.callback_query(F.data == CB_LESSONS_LIST)
async def back_to_lessons(callback: CallbackQuery, db: Database) -> None:
    if callback.from_user is None or callback.message is None:
        await callback.answer()
        return
    completed = await db.get_completed_lessons(callback.from_user.id)
    await callback.message.edit_text(
        "📚 <b>Список уроков</b>\nВыбери урок, чтобы начать:",
        reply_markup=lessons_list_kb(completed),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(CB_LESSON) & ~F.data.startswith(CB_LESSON_DONE))
async def open_lesson(callback: CallbackQuery) -> None:
    if callback.message is None or callback.data is None:
        await callback.answer()
        return
    try:
        lesson_id = int(callback.data.removeprefix(CB_LESSON))
    except ValueError:
        await callback.answer("Некорректный урок", show_alert=True)
        return

    lesson = get_lesson(lesson_id)
    if lesson is None:
        await callback.answer("Урок не найден", show_alert=True)
        return

    text = (
        f"<b>Урок {lesson.id} из {len(LESSONS)}</b>\n"
        f"<b>{lesson.title}</b>\n\n{lesson.content}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=lesson_view_kb(lesson.id, len(LESSONS)),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(CB_LESSON_DONE))
async def mark_done(callback: CallbackQuery, db: Database) -> None:
    if callback.from_user is None or callback.data is None:
        await callback.answer()
        return
    try:
        lesson_id = int(callback.data.removeprefix(CB_LESSON_DONE))
    except ValueError:
        await callback.answer("Некорректный урок", show_alert=True)
        return

    await db.mark_lesson_completed(callback.from_user.id, lesson_id)
    await callback.answer("✅ Отмечено как пройденный!", show_alert=False)
