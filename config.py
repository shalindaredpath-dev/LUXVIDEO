"""Конфигурация бота. Загружает переменные окружения из .env."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_path: str


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "Не задан BOT_TOKEN. Создайте файл .env на основе .env.example "
            "и укажите токен, полученный у @BotFather."
        )
    db_path = os.getenv("DB_PATH", "bot.db")
    return Config(bot_token=token, db_path=db_path)
