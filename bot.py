"""Точка входа Telegram-бота для обучения нейронным сетям."""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import TelegramObject

from config import Config, load_config
from db.database import Database
from handlers import common, glossary, lessons, quiz, resources, subscription
from middlewares.subscription import SubscriptionMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class ContextMiddleware(BaseMiddleware):
    """Прокидывает Database и параметры канала в каждый хендлер через kwargs."""

    def __init__(self, db: Database, config: Config) -> None:
        self.db = db
        self.config = config

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["db"] = self.db
        data["required_channel"] = self.config.required_channel
        data["channel_invite_url"] = self.config.channel_invite_url
        return await handler(event, data)


async def main() -> None:
    config = load_config()

    db = Database(config.db_path)
    await db.init()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # 1. Контекст (db + параметры канала) — должен идти ПЕРВЫМ
    ctx_mw = ContextMiddleware(db, config)
    dp.message.middleware(ctx_mw)
    dp.callback_query.middleware(ctx_mw)

    # 2. Проверка обязательной подписки — блокирует все хендлеры,
    #    кроме кнопки «Я подписался»
    sub_mw = SubscriptionMiddleware(
        channel=config.required_channel,
        invite_url=config.channel_invite_url,
    )
    dp.message.middleware(sub_mw)
    dp.callback_query.middleware(sub_mw)

    # Подключаем роутеры
    dp.include_router(subscription.router)  # обработка «Я подписался»
    dp.include_router(common.router)
    dp.include_router(lessons.router)
    dp.include_router(glossary.router)
    dp.include_router(quiz.router)
    dp.include_router(resources.router)

    logger.info(
        "Бот запускается. Обязательная подписка: %s", config.required_channel
    )
    await bot.delete_webhook(drop_pending_updates=True)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")
