from __future__ import annotations

import base64
import hashlib
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from symbioverse.core.config import Settings
from symbioverse.core.schemas import SymbiontMemorySnapshot, SymbiontResponse


@dataclass
class InteractionRecord:
    user_input: str
    response: SymbiontResponse


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class OptionalEncryptor:
    def __init__(self, raw_key: str) -> None:
        self._fernet: Fernet | None = None
        if raw_key.strip():
            digest = hashlib.sha256(raw_key.encode("utf-8")).digest()
            fernet_key = base64.urlsafe_b64encode(digest)
            self._fernet = Fernet(fernet_key)

    def encrypt(self, value: str) -> str:
        if not self._fernet:
            return value
        return self._fernet.encrypt(value.encode("utf-8")).decode("utf-8")

    def decrypt(self, value: str) -> str:
        if not self._fernet:
            return value
        try:
            return self._fernet.decrypt(value.encode("utf-8")).decode("utf-8")
        except InvalidToken:
            return ""


class MemoryStore:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.db_file: Path = settings.database_file
        self.db_file.parent.mkdir(parents=True, exist_ok=True)
        self.encryptor = OptionalEncryptor(settings.memory_encryption_key)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_file)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id TEXT PRIMARY KEY,
                    profile_text TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    user_input TEXT NOT NULL,
                    response_text TEXT NOT NULL,
                    inferred_emotion TEXT NOT NULL,
                    world_suggestion TEXT NOT NULL,
                    reality_task TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def upsert_user_profile(self, user_id: str, profile_text: str) -> None:
        encrypted = self.encryptor.encrypt(profile_text)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_profiles (user_id, profile_text, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id)
                DO UPDATE SET profile_text=excluded.profile_text, updated_at=excluded.updated_at
                """,
                (user_id, encrypted, _utc_now_iso()),
            )
            conn.commit()

    def append_profile_note(self, user_id: str, note: str, max_len: int = 3000) -> None:
        current = self.get_user_profile(user_id)
        merged = (current + "\n- " + note).strip() if current else note
        if len(merged) > max_len:
            merged = merged[-max_len:]
        self.upsert_user_profile(user_id, merged)

    def get_user_profile(self, user_id: str) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT profile_text FROM user_profiles WHERE user_id = ?", (user_id,)
            ).fetchone()
        if not row:
            return ""
        return self.encryptor.decrypt(row["profile_text"])

    def save_interaction(self, user_id: str, record: InteractionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO interactions (
                    user_id, user_input, response_text, inferred_emotion,
                    world_suggestion, reality_task, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    self.encryptor.encrypt(record.user_input),
                    self.encryptor.encrypt(record.response.reply_text),
                    record.response.inferred_emotion,
                    record.response.world_building_suggestion,
                    record.response.reality_bleed_task,
                    _utc_now_iso(),
                ),
            )
            conn.commit()

    def get_recent_interactions(self, user_id: str, limit: int = 6) -> list[sqlite3.Row]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT user_input, response_text, inferred_emotion
                FROM interactions
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
        return rows

    def load_snapshot(self, user_id: str) -> SymbiontMemorySnapshot:
        profile = self.get_user_profile(user_id) or "لا يوجد ملف شخصي بعد."
        rows = self.get_recent_interactions(user_id)

        recent_context: list[str] = []
        emotions: list[str] = []
        for row in rows:
            user_text = self.encryptor.decrypt(row["user_input"])
            bot_text = self.encryptor.decrypt(row["response_text"])
            recent_context.append(f"المستخدم: {user_text} | السيمبيونت: {bot_text}")
            emotions.append(row["inferred_emotion"])

        return SymbiontMemorySnapshot(
            user_profile=profile,
            recent_context=list(reversed(recent_context)),
            emotion_history=list(reversed(emotions)),
        )
