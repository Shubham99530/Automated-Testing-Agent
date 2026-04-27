from __future__ import annotations

import json
from typing import Any, Dict

from db import Database
from exceptions import InsufficientStockError, InsufficientWalletError
from services.pricing import PricingService


class CheckoutService:
    def __init__(self, db: Database) -> None:
        self.db = db
        self.pricing = PricingService(db)

    def checkout(self, user_id: int, test_tag: str | None = None) -> Dict[str, Any]:
        pricing = self.pricing.calculate_cart(user_id)
        if not pricing["lines"]:
            return {"success": False, "reason": "cart_empty"}

        for line in pricing["lines"]:
            if line["quantity"] > line["stock"]:
                raise InsufficientStockError(f"not enough stock for product {line['product_id']}")

        wallet_row = self.db.conn.execute("SELECT wallet FROM users WHERE id = ?", (user_id,)).fetchone()
        wallet = float(wallet_row["wallet"])
        if wallet < pricing["final_total"]:
            raise InsufficientWalletError(
                f"insufficient wallet balance: needed {pricing['final_total']}, available {wallet}"
            )

        with self.db.transaction() as conn:
            order_cursor = conn.execute(
                "INSERT INTO orders (user_id, subtotal, discount_total, final_total, test_tag) VALUES (?, ?, ?, ?, ?)",
                (user_id, pricing["subtotal"], pricing["discount_total"], pricing["final_total"], test_tag),
            )
            order_id = order_cursor.lastrowid
            for line in pricing["lines"]:
                conn.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (line["quantity"], line["product_id"]),
                )
                conn.execute(
                    """
                    INSERT INTO order_items (
                        order_id, product_id, quantity, unit_price, line_subtotal,
                        line_discount, line_total, applied_promotions
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        line["product_id"],
                        line["quantity"],
                        line["unit_price"],
                        line["line_subtotal"],
                        line["line_discount"],
                        line["line_total"],
                        json.dumps(line["applied_promotions"]),
                    ),
                )
            conn.execute("UPDATE users SET wallet = wallet - ? WHERE id = ?", (pricing["final_total"], user_id))
            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        return {"success": True, "order_id": order_id, **pricing}
