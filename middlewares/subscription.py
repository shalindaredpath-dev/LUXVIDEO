"""Middleware обязательной подписки на канал.

Логика:
- Перед любым хендлером проверяем, состоит ли пользователь в канале.
- Если состоит (member / administrator / creator) — пропускаем дальше.
- Если нет — отвечаем сообщением «подпишитесь» и НЕ передаём событие
  в хендлер. Исключение: callback с data="check_sub" — он обрабатывается
  в handlers/subscription.py отдельно.
"""
from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware, Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message, TelegramObject

from keyboards.inline import CB_CHECK_SUB, subscription_kb

logger = logging.getLogger(__name__)

# Статусы, означающие активную подписку
SUBSCRIBED_STATUSES = {"member", "administrator", "creator"}

# Текст приглашения подписаться
SUBSCRIBE_TEXT = (
    "🔒 <b>Доступ только для подписчиков канала</b>\n\n"
    "Чтобы пользоваться ботом, подпишись на наш канал — "
    "там полезные материалы по нейронным сетям и AI.\n\n"
    "1. Нажми «📢 Подписаться» и подпишись на канал\n"
    "2. Вернись и нажми «✅ Я подписался»"
)


class SubscriptionMiddleware(BaseMiddleware):
    """Блокирует доступ к боту для не-подписчиков канала."""

    def __init__(self, channel: str, invite_url: str) -> None:
        self.channel = channel
        self.invite_url = invite_url

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # Достаём пользователя и bot из контекста
        bot: Bot | None = data.get("bot")
        user = data.get("event_from_user")
        if bot is None or user is None:
            return await handler(event, data)

        # Кнопку «Я подписался» пропускаем — её обрабатывает отдельный хендлер
        if isinstance(event, CallbackQuery) and event.data == CB_CHECK_SUB:
            return await handler(event, data)

        if await is_subscribed(bot, self.channel, user.id):
            return await handler(event, data)

        # Пользователь не подписан — показываем приглашение и блокируем хендлер
        await self._send_gate(event)
        return None

    async def _send_gate(self, event: TelegramObject) -> None:
        kb = subscription_kb(self.invite_url)
        if isinstance(event, Message):
            await event.answer(SUBSCRIBE_TEXT, reply_markup=kb)
        elif isinstance(event, CallbackQuery):
            await event.answer(
                "Сначала подпишись на канал 🔒", show_alert=True
            )
            if event.message is not None:
                try:
                    await event.message.answer(SUBSCRIBE_TEXT, reply_markup=kb)
                except TelegramAPIError as exc:
                    logger.warning("Не смогли отправить gate-сообщение: %s", exc)


async def is_subscribed(bot: Bot, channel: str, user_id: int) -> bool:
    """Проверяет членство пользователя в канале.

    Если бот не имеет доступа к каналу (не админ, канал не существует и т. п.) —
    считаем пользователя НЕ подписанным и логируем предупреждение.
    """
    try:
        member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
    except TelegramAPIError as exc:
        logger.warning(
            "Не удалось проверить подписку пользователя %s в %s: %s",
            user_id, channel, exc,
        )
        return False
    return member.status in SUBSCRIBED_STATUSES
