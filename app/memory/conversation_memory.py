import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

from app.core.config import DATABASE_PATH


class ConversationMemory:

    def __init__(self, db_path: str | Path = DATABASE_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row

        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize_database(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL
                        CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                ON messages (conversation_id, id)
                """
            )

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ):
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("Invalid conversation ID.")

        if role not in ("user", "assistant"):
            raise ValueError("Role must be user or assistant.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message cannot be empty.")

        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO messages (
                    conversation_id,
                    role,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    conversation_id,
                    role,
                    content,
                    created_at,
                ),
            )

            return cursor.lastrowid

    def get_messages(
        self,
        conversation_id: str,
        limit: int = 20,
    ):
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("Invalid conversation ID.")

        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError("Limit must be a positive integer.")

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT role, content, created_at
                FROM (
                    SELECT id, role, content, created_at
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                )
                ORDER BY id ASC
                """,
                (conversation_id, limit),
            ).fetchall()

        return [dict(row) for row in rows]
