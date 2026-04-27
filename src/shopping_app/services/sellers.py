from __future__ import annotations

import sqlite3
from typing import Any, Dict

from db import Database
from exceptions import AuthenticationError, ValidationError


class SellerService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create_seller(self, username: str, age: int, gender: str, password: str, test_tag: str | None = None) -> Dict[str, Any]:
        if age <= 0:
            raise ValidationError("age must be greater than 0")
        try:
            with self.db.transaction() as conn:
                cursor = conn.execute(
                    "INSERT INTO sellers (username, age, gender, password, test_tag) VALUES (?, ?, ?, ?, ?)",
                    (username, age, gender, password, test_tag),
                )
            return {"success": True, "seller_id": cursor.lastrowid, "username": username}
        except sqlite3.IntegrityError as exc:
            raise ValidationError(f"seller '{username}' already exists") from exc

    def authenticate_seller(self, username: str, password: str) -> Dict[str, Any]:
        row = self.db.conn.execute(
            "SELECT id, username FROM sellers WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        if not row:
            raise AuthenticationError("invalid seller credentials")
        return dict(row)
