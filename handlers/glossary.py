"""Хендлеры раздела «Глоссарий»."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from data.glossary import GLOSSARY
from keyboards.inline import (
    CB_GLOSSARY_LIST,
    CB_GLOSSARY_TERM,
    glossary_list_kb,
    glossary_term_kb,
)
from keyboards.reply import BTN_GLOSSARY

router = Router(name="glossary")


@router.message(F.text == BTN_GLOSSARY)
@router.message(Command("glossary"))
async def show_glossary(message: Message) -> None:
    await message.answer(
        "📖 <b>Глоссарий</b>\nВыбери термин, чтобы посмотреть определение:",
        reply_markup=glossary_list_kb(),
    )


@router.callback_query(F.data == CB_GLOSSARY_LIST)
async def back_to_glossary(callback: CallbackQuery) -> None:
    if callback.message is None:
        await callback.answer()
        return
    await callback.message.edit_text(
        "📖 <b>Глоссарий</b>\nВыбери термин, чтобы посмотреть определение:",
        reply_markup=glossary_list_kb(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(CB_GLOSSARY_TERM))
async def show_term(callback: CallbackQuery) -> None:
    if callback.message is None or callback.data is None:
        await callback.answer()
        return
    try:
        idx = int(callback.data.removeprefix(CB_GLOSSARY_TERM))
    except ValueError:
        await callback.answer("Некорректный термин", show_alert=True)
        return

    terms = list(GLOSSARY.keys())
    if not 0 <= idx < len(terms):
        await callback.answer("Термин не найден", show_alert=True)
        return

    term = terms[idx]
    definition = GLOSSARY[term]
    await callback.message.edit_text(
        f"📖 <b>{term}</b>\n\n{definition}",
        reply_markup=glossary_term_kb(),
    )
    await callback.answer()
