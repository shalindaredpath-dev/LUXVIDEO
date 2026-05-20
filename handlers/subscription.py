"""Хендлер кнопки «✅ Я подписался» для повторной проверки подписки."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery

from db.database import Database
from handlers.common import WELCOME_TEXT
from keyboards.inline import CB_CHECK_SUB, subscription_kb
from keyboards.reply import main_menu_kb
from middlewares.subscription import is_subscribed

router = Router(name="subscription")


@router.callback_query(F.data == CB_CHECK_SUB)
async def recheck_subscription(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    required_channel: str,
    channel_invite_url: str,
) -> None:
    user = callback.from_user
    if user is None or callback.message is None:
        await callback.answer()
        return

    if await is_subscribed(bot, required_channel, user.id):
        # Сохраняем пользователя и открываем доступ
        await db.upsert_user(
            user_id=user.id, username=user.username, full_name=user.full_name
        )
        await callback.answer("Спасибо за подписку! 🎉", show_alert=False)
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer(
            WELCOME_TEXT.format(name=user.first_name),
            reply_markup=main_menu_kb(),
        )
    else:
        await callback.answer(
            "Похоже, ты ещё не подписан. Проверь подписку и попробуй снова.",
            show_alert=True,
        )
        # Обновим клавиатуру на всякий случай (если ссылка изменилась)
        try:
            await callback.message.edit_reply_markup(
                reply_markup=subscription_kb(channel_invite_url)
            )
        except Exception:
            pass
