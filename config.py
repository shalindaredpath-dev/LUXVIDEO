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
    required_channel: str  # username с @ или числовой chat_id (-100...)
    channel_invite_url: str  # ссылка для кнопки «Подписаться»


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "Не задан BOT_TOKEN. Создайте файл .env на основе .env.example "
            "и укажите токен, полученный у @BotFather."
        )

    channel = os.getenv("REQUIRED_CHANNEL", "").strip()
    if not channel:
        raise RuntimeError(
            "Не задан REQUIRED_CHANNEL. Укажите в .env username канала "
            "(например, @my_channel) — обязательная подписка не работает без него."
        )

    invite_url = os.getenv("CHANNEL_INVITE_URL", "").strip()
    if not invite_url:
        # Авто-формирование ссылки для публичных каналов вида @username
        if channel.startswith("@"):
            invite_url = f"https://t.me/{channel.lstrip('@')}"
        else:
            raise RuntimeError(
                "Канал указан числовым ID, поэтому нужно явно задать "
                "CHANNEL_INVITE_URL (invite-ссылку для приватного канала)."
            )

    return Config(
        bot_token=token,
        db_path=os.getenv("DB_PATH", "bot.db"),
        required_channel=channel,
        channel_invite_url=invite_url,
    )
