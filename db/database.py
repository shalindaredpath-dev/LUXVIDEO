"""Асинхронный слой работы с SQLite для хранения прогресса пользователей."""
from __future__ import annotations

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id        INTEGER PRIMARY KEY,
    username       TEXT,
    full_name      TEXT,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lesson_progress (
    user_id        INTEGER NOT NULL,
    lesson_id      INTEGER NOT NULL,
    completed_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, lesson_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS quiz_results (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL,
    correct        INTEGER NOT NULL,
    total          INTEGER NOT NULL,
    finished_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
"""


class Database:
    """Тонкая обёртка над aiosqlite с готовыми методами для бота."""

    def __init__(self, path: str) -> None:
        self._path = path

    async def init(self) -> None:
        async with aiosqlite.connect(self._path) as db:
            await db.executescript(SCHEMA)
            await db.commit()

    # ---------- Пользователи ----------
    async def upsert_user(
        self, user_id: int, username: str | None, full_name: str
    ) -> None:
        async with aiosqlite.connect(self._path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, username, full_name)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name
                """,
                (user_id, username, full_name),
            )
            await db.commit()

    # ---------- Прогресс по урокам ----------
    async def mark_lesson_completed(self, user_id: int, lesson_id: int) -> None:
        async with aiosqlite.connect(self._path) as db:
            await db.execute(
                """
                INSERT OR IGNORE INTO lesson_progress (user_id, lesson_id)
                VALUES (?, ?)
                """,
                (user_id, lesson_id),
            )
            await db.commit()

    async def get_completed_lessons(self, user_id: int) -> set[int]:
        async with aiosqlite.connect(self._path) as db:
            cursor = await db.execute(
                "SELECT lesson_id FROM lesson_progress WHERE user_id = ?",
                (user_id,),
            )
            rows = await cursor.fetchall()
            return {row[0] for row in rows}

    # ---------- Результаты викторины ----------
    async def save_quiz_result(
        self, user_id: int, correct: int, total: int
    ) -> None:
        async with aiosqlite.connect(self._path) as db:
            await db.execute(
                "INSERT INTO quiz_results (user_id, correct, total) VALUES (?, ?, ?)",
                (user_id, correct, total),
            )
            await db.commit()

    async def get_best_quiz(self, user_id: int) -> tuple[int, int] | None:
        async with aiosqlite.connect(self._path) as db:
            cursor = await db.execute(
                """
                SELECT correct, total
                FROM quiz_results
                WHERE user_id = ?
                ORDER BY (CAST(correct AS REAL) / total) DESC, finished_at DESC
                LIMIT 1
                """,
                (user_id,),
            )
            row = await cursor.fetchone()
            return (row[0], row[1]) if row else None

    async def get_quiz_attempts(self, user_id: int) -> int:
        async with aiosqlite.connect(self._path) as db:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM quiz_results WHERE user_id = ?",
                (user_id,),
            )
            row = await cursor.fetchone()
            return row[0] if row else 0
