"""Хендлер раздела «Ресурсы»."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from data.resources import RESOURCES_TEXT
from keyboards.reply import BTN_RESOURCES, main_menu_kb

router = Router(name="resources")


@router.message(F.text == BTN_RESOURCES)
@router.message(Command("resources"))
async def show_resources(message: Message) -> None:
    await message.answer(
        RESOURCES_TEXT,
        reply_markup=main_menu_kb(),
        disable_web_page_preview=True,
    )
