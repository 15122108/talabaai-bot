"""SQLite bazasi: foydalanuvchilar, tillar, profil va suhbat tarixi."""
import sqlite3
from contextlib import closing
from datetime import datetime

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    lang        TEXT NOT NULL DEFAULT 'uz',
    name        TEXT,
    group_name  TEXT,
    university  TEXT,
    teacher     TEXT,
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    role        TEXT NOT NULL,
    content     TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_messages_user ON messages(user_id, id);

CREATE TABLE IF NOT EXISTS group_scores (
    chat_id    INTEGER NOT NULL,
    user_id    INTEGER NOT NULL,
    name       TEXT,
    score      INTEGER NOT NULL DEFAULT 0,
    answered   INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT,
    PRIMARY KEY (chat_id, user_id)
);

CREATE TABLE IF NOT EXISTS poll_meta (
    poll_id      TEXT PRIMARY KEY,
    chat_id      INTEGER,
    correct_index INTEGER NOT NULL DEFAULT 0,
    idx          INTEGER NOT NULL DEFAULT 0,
    total        INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT
);
"""

PROFILE_FIELDS = ("name", "group_name", "university", "teacher")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(_conn()) as conn, conn:
        conn.executescript(SCHEMA)


def get_user(user_id: int) -> dict | None:
    with closing(_conn()) as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def create_user(user_id: int, lang: str = "uz") -> None:
    now = datetime.utcnow().isoformat()
    with closing(_conn()) as conn, conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (user_id, lang, created_at) VALUES (?, ?, ?)",
            (user_id, lang, now),
        )


def set_lang(user_id: int, lang: str) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            """INSERT INTO users (user_id, lang, created_at) VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET lang = excluded.lang""",
            (user_id, lang, datetime.utcnow().isoformat()),
        )


def update_profile(user_id: int, **fields) -> None:
    data = {k: v for k, v in fields.items() if k in PROFILE_FIELDS and v is not None}
    if not data:
        return
    assignments = ", ".join(f"{key} = ?" for key in data)
    values = list(data.values()) + [user_id]
    with closing(_conn()) as conn, conn:
        conn.execute(f"UPDATE users SET {assignments} WHERE user_id = ?", values)


def add_message(user_id: int, role: str, content: str) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            "INSERT INTO messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (user_id, role, content, datetime.utcnow().isoformat()),
        )


def get_history(user_id: int, limit: int = 16) -> list[tuple[str, str]]:
    with closing(_conn()) as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [(row["role"], row["content"]) for row in reversed(rows)]


def clear_history(user_id: int) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))


def record_group_answer(chat_id: int, user_id: int, name: str, is_correct: bool) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            """
            INSERT INTO group_scores(chat_id, user_id, name, score, answered, updated_at)
            VALUES (?, ?, ?, ?, 1, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET
                name = excluded.name,
                score = group_scores.score + excluded.score,
                answered = group_scores.answered + 1,
                updated_at = excluded.updated_at
            """,
            (
                int(chat_id),
                int(user_id),
                name,
                1 if is_correct else 0,
                datetime.utcnow().isoformat(),
            ),
        )


def get_group_scores(chat_id: int) -> list[dict]:
    with closing(_conn()) as conn:
        rows = conn.execute(
            """
            SELECT chat_id, user_id, name, score, answered, updated_at
            FROM group_scores
            WHERE chat_id = ?
            ORDER BY score DESC, answered DESC
            """,
            (int(chat_id),),
        ).fetchall()
    return [dict(row) for row in rows]


def clear_group_scores(chat_id: int) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute("DELETE FROM group_scores WHERE chat_id = ?", (int(chat_id),))


def set_poll_meta(poll_id: str, chat_id: int, correct_index: int, idx: int, total: int) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            """
            INSERT INTO poll_meta(poll_id, chat_id, correct_index, idx, total, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(poll_id) DO UPDATE SET
                chat_id = excluded.chat_id,
                correct_index = excluded.correct_index,
                idx = excluded.idx,
                total = excluded.total
            """,
            (
                str(poll_id),
                int(chat_id),
                int(correct_index),
                int(idx),
                int(total),
                datetime.utcnow().isoformat(),
            ),
        )


def get_poll_meta(poll_id: str) -> dict | None:
    with closing(_conn()) as conn:
        row = conn.execute(
            "SELECT * FROM poll_meta WHERE poll_id = ?", (str(poll_id),)
        ).fetchone()
    return dict(row) if row else None
