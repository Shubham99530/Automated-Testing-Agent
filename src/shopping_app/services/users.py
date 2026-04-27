from __future__ import annotations

import sqlite3
from typing import Any, Dict

from db import Database
from exceptions import AuthenticationError, ValidationError


class UserService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create_user(self, username: str, age: int, gender: str, password: str, test_tag: str | None = None) -> Dict[str, Any]:
        if age <= 0:
            raise ValidationError("age must be greater than 0")
        if not username or not password:
            raise ValidationError("username and password are required")
        try:
            with self.db.transaction() as conn:
                cursor = conn.execute(
                    "INSERT INTO users (username, age, gender, password, test_tag) VALUES (?, ?, ?, ?, ?)",
                    (username, age, gender, password, test_tag),
                )
            return {"success": True, "user_id": cursor.lastrowid, "username": username}
        except sqlite3.IntegrityError as exc:
            raise ValidationError(f"user '{username}' already exists") from exc

    def authenticate_user(self, username: str, password: str) -> Dict[str, Any]:
        row = self.db.conn.execute(
            "SELECT id, username, wallet FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        if not row:
            raise AuthenticationError("invalid user credentials")
        return dict(row)

    def add_wallet_funds(self, user_id: int, amount: float) -> Dict[str, Any]:
        if amount <= 0:
            raise ValidationError("amount must be > 0")
        with self.db.transaction() as conn:
            conn.execute("UPDATE users SET wallet = wallet + ? WHERE id = ?", (amount, user_id))
        return {"success": True, "user_id": user_id, "amount_added": amount, "wallet": self.get_wallet(user_id)}

    def get_wallet(self, user_id: int) -> float:
        row = self.db.conn.execute("SELECT wallet FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            raise ValidationError(f"user_id {user_id} not found")
        return float(row["wallet"])
