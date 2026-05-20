"""Хендлеры раздела «Викторина» с использованием FSM."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from data.quiz import QUESTIONS
from db.database import Database
from keyboards.inline import (
    CB_QUIZ_ANSWER,
    CB_QUIZ_START,
    quiz_answer_kb,
    quiz_start_kb,
)
from keyboards.reply import BTN_QUIZ

router = Router(name="quiz")


class QuizState(StatesGroup):
    in_progress = State()


@router.message(F.text == BTN_QUIZ)
@router.message(Command("quiz"))
async def quiz_intro(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        f"🧠 <b>Викторина по нейронным сетям</b>\n\n"
        f"Тебя ждут <b>{len(QUESTIONS)}</b> вопросов с вариантами ответа. "
        f"После каждого вопроса я покажу правильный ответ и пояснение.\n\n"
        f"Готов? 👇",
        reply_markup=quiz_start_kb(),
    )


@router.callback_query(F.data == CB_QUIZ_START)
async def start_quiz(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.message is None:
        await callback.answer()
        return
    await state.set_state(QuizState.in_progress)
    await state.update_data(question_idx=0, correct=0)
    await _ask_question(callback, 0)


async def _ask_question(callback: CallbackQuery, idx: int) -> None:
    if callback.message is None:
        return
    question = QUESTIONS[idx]
    text = (
        f"<b>Вопрос {idx + 1} из {len(QUESTIONS)}</b>\n\n"
        f"{question.text}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=quiz_answer_kb(idx, question.options),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(CB_QUIZ_ANSWER), QuizState.in_progress)
async def handle_answer(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if callback.message is None or callback.data is None or callback.from_user is None:
        await callback.answer()
        return

    payload = callback.data.removeprefix(CB_QUIZ_ANSWER)
    try:
        q_idx_str, ans_idx_str = payload.split(":")
        q_idx, ans_idx = int(q_idx_str), int(ans_idx_str)
    except ValueError:
        await callback.answer("Некорректный ответ", show_alert=True)
        return

    data = await state.get_data()
    expected_idx = data.get("question_idx", 0)
    if q_idx != expected_idx:
        # Защита от двойного нажатия / устаревшего сообщения
        await callback.answer("Этот вопрос уже отвечен.", show_alert=False)
        return

    question = QUESTIONS[q_idx]
    is_correct = ans_idx == question.correct_index
    correct_count = data.get("correct", 0) + (1 if is_correct else 0)

    chosen = question.options[ans_idx]
    right = question.options[question.correct_index]

    if is_correct:
        feedback = f"✅ <b>Верно!</b>\n\n💡 {question.explanation}"
    else:
        feedback = (
            f"❌ <b>Неверно.</b>\nТы выбрал: <i>{chosen}</i>\n"
            f"Правильный ответ: <b>{right}</b>\n\n"
            f"💡 {question.explanation}"
        )

    next_idx = q_idx + 1
    if next_idx < len(QUESTIONS):
        await state.update_data(question_idx=next_idx, correct=correct_count)
        next_question = QUESTIONS[next_idx]
        text = (
            f"{feedback}\n\n"
            f"───────────────\n"
            f"<b>Вопрос {next_idx + 1} из {len(QUESTIONS)}</b>\n\n"
            f"{next_question.text}"
        )
        await callback.message.edit_text(
            text,
            reply_markup=quiz_answer_kb(next_idx, next_question.options),
        )
        await callback.answer("Верно! ✅" if is_correct else "Неверно ❌")
        return

    # Викторина завершена
    total = len(QUESTIONS)
    await db.save_quiz_result(callback.from_user.id, correct_count, total)
    await state.clear()

    percent = round(correct_count / total * 100)
    if percent == 100:
        verdict = "🏆 Идеально! Ты — настоящий ниндзя нейросетей!"
    elif percent >= 70:
        verdict = "🎉 Отличный результат! База уверенная."
    elif percent >= 40:
        verdict = "👍 Неплохо, но есть куда расти. Перечитай уроки!"
    else:
        verdict = "📚 Стоит вернуться к урокам — и попробовать ещё раз."

    summary = (
        f"{feedback}\n\n"
        f"───────────────\n"
        f"🏁 <b>Викторина завершена!</b>\n\n"
        f"Правильных ответов: <b>{correct_count} / {total}</b> ({percent}%)\n\n"
        f"{verdict}\n\n"
        f"Чтобы пройти ещё раз — нажми /quiz."
    )
    await callback.message.edit_text(summary)
    await callback.answer("Готово!")
