"""Общие хендлеры: /start, /help, главное меню, прогресс, о боте."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from data.lessons import LESSONS
from db.database import Database
from keyboards.reply import (
    BTN_ABOUT,
    BTN_PROGRESS,
    main_menu_kb,
)

router = Router(name="common")


WELCOME_TEXT = (
    "👋 Привет, <b>{name}</b>!\n\n"
    "Я — бот, который поможет тебе разобраться в <b>нейронных сетях</b> "
    "с нуля. Здесь ты найдёшь:\n\n"
    "📚 <b>Уроки</b> — от перцептрона до трансформеров\n"
    "📖 <b>Глоссарий</b> — все основные термины\n"
    "🧠 <b>Викторину</b> — проверь свои знания\n"
    "🔗 <b>Ресурсы</b> — куда идти дальше\n"
    "📊 <b>Прогресс</b> — отслеживай, что уже изучил\n\n"
    "Выбери раздел в меню снизу 👇"
)

HELP_TEXT = (
    "<b>Команды бота:</b>\n\n"
    "/start — главное меню\n"
    "/lessons — список уроков\n"
    "/glossary — глоссарий\n"
    "/quiz — пройти викторину\n"
    "/resources — полезные ссылки\n"
    "/progress — мой прогресс\n"
    "/help — эта справка\n\n"
    "Также можно пользоваться кнопками меню."
)

ABOUT_TEXT = (
    "🤖 <b>О боте</b>\n\n"
    "Этот бот создан, чтобы помочь новичкам сделать первые шаги в мире "
    "нейронных сетей и глубокого обучения.\n\n"
    "Все материалы — на русском, структурированы от простого к сложному. "
    "Прогресс по урокам и викторинам сохраняется автоматически.\n\n"
    "Хорошего обучения! 🚀"
)


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database) -> None:
    user = message.from_user
    if user is not None:
        await db.upsert_user(
            user_id=user.id,
            username=user.username,
            full_name=user.full_name,
        )
    name = user.first_name if user else "друг"
    await message.answer(
        WELCOME_TEXT.format(name=name),
        reply_markup=main_menu_kb(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT, reply_markup=main_menu_kb())


@router.message(F.text == BTN_ABOUT)
@router.message(Command("about"))
async def cmd_about(message: Message) -> None:
    await message.answer(ABOUT_TEXT, reply_markup=main_menu_kb())


@router.message(F.text == BTN_PROGRESS)
@router.message(Command("progress"))
async def cmd_progress(message: Message, db: Database) -> None:
    user = message.from_user
    if user is None:
        return

    completed = await db.get_completed_lessons(user.id)
    total = len(LESSONS)
    percent = round(len(completed) / total * 100) if total else 0
    bar_filled = "█" * (percent // 10)
    bar_empty = "░" * (10 - percent // 10)

    best = await db.get_best_quiz(user.id)
    attempts = await db.get_quiz_attempts(user.id)

    lines = [
        f"📊 <b>Прогресс пользователя {user.first_name}</b>\n",
        f"<b>Уроки:</b> {len(completed)} / {total} ({percent}%)",
        f"<code>{bar_filled}{bar_empty}</code>\n",
    ]
    if best:
        lines.append(
            f"<b>Викторина:</b> попыток — {attempts}, "
            f"лучший результат — {best[0]}/{best[1]}"
        )
    else:
        lines.append("<b>Викторина:</b> ещё не пройдена. Попробуй! 🧠")

    await message.answer("\n".join(lines), reply_markup=main_menu_kb())
