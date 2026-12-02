"""SQLite FSM storage: bot restart qilsa ham quiz holati o'chmaydi."""
import json
import sqlite3
from typing import Any, Mapping

from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey


class SqliteStorage(BaseStorage):
    def __init__(self, path: str) -> None:
        self._path = path
        self._conn = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute("PRAGMA busy_timeout=10000")
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS fsm_state (
                key TEXT PRIMARY KEY,
                state TEXT
            );
            CREATE TABLE IF NOT EXISTS fsm_data (
                key TEXT PRIMARY KEY,
                data TEXT NOT NULL DEFAULT '{}'
            );
            """
        )
        self._conn.commit()

    @staticmethod
    def _key(key: StorageKey) -> str:
        payload = {
            "bot_id": key.bot_id,
            "chat_id": key.chat_id,
            "user_id": key.user_id,
            "thread_id": key.thread_id,
            "business_connection_id": key.business_connection_id,
            "destiny": key.destiny,
            "is_guest": key.is_guest,
        }
        return json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        serialized = None if state is None else str(state)
        with self._conn:
            self._conn.execute(
                "INSERT INTO fsm_state(key, state) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET state=excluded.state",
                (self._key(key), serialized),
            )

    async def get_state(self, key: StorageKey) -> str | None:
        row = self._conn.execute(
            "SELECT state FROM fsm_state WHERE key=?", (self._key(key),)
        ).fetchone()
        return row["state"] if row else None

    async def set_data(self, key: StorageKey, data: Mapping[str, Any]) -> None:
        serialized = json.dumps(dict(data), ensure_ascii=False, default=str)
        with self._conn:
            self._conn.execute(
                "INSERT INTO fsm_data(key, data) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET data=excluded.data",
                (self._key(key), serialized),
            )

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        row = self._conn.execute(
            "SELECT data FROM fsm_data WHERE key=?", (self._key(key),)
        ).fetchone()
        if not row:
            return {}
        try:
            data = json.loads(row["data"] or "{}")
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, TypeError):
            return {}

    async def close(self) -> None:
        try:
            self._conn.commit()
            self._conn.close()
        except Exception:
            pass
