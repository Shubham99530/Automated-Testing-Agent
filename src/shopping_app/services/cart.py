from __future__ import annotations

from typing import Any, Dict, List

from db import Database
from exceptions import InsufficientStockError, NotFoundError, ValidationError


class CartService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def add_to_cart(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        if quantity <= 0:
            raise ValidationError("quantity must be > 0")
        product = self.db.conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()
        if not product:
            raise NotFoundError(f"product {product_id} not found")
        existing = self.db.conn.execute(
            "SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user_id, product_id),
        ).fetchone()
        current_qty = int(existing["quantity"]) if existing else 0
        requested = current_qty + quantity
        if requested > int(product["stock"]):
            raise InsufficientStockError("not enough stock available")
        with self.db.transaction() as conn:
            if existing:
                conn.execute(
                    "UPDATE cart_items SET quantity = quantity + ? WHERE user_id = ? AND product_id = ?",
                    (quantity, user_id, product_id),
                )
            else:
                conn.execute(
                    "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)",
                    (user_id, product_id, quantity),
                )
        return {"success": True, "user_id": user_id, "product_id": product_id, "quantity_added": quantity}

    def remove_from_cart(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        if quantity <= 0:
            raise ValidationError("quantity must be > 0")
        row = self.db.conn.execute(
            "SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user_id, product_id),
        ).fetchone()
        if not row:
            raise NotFoundError("product not found in cart")
        current = int(row["quantity"])
        with self.db.transaction() as conn:
            if quantity >= current:
                conn.execute("DELETE FROM cart_items WHERE user_id = ? AND product_id = ?", (user_id, product_id))
                remaining = 0
            else:
                conn.execute(
                    "UPDATE cart_items SET quantity = quantity - ? WHERE user_id = ? AND product_id = ?",
                    (quantity, user_id, product_id),
                )
                remaining = current - quantity
        return {"success": True, "user_id": user_id, "product_id": product_id, "remaining_quantity": remaining}

    def clear_cart(self, user_id: int) -> Dict[str, Any]:
        with self.db.transaction() as conn:
            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        return {"success": True, "user_id": user_id, "cart_cleared": True}

    def get_cart_items(self, user_id: int) -> List[Dict[str, Any]]:
        rows = self.db.conn.execute(
            """
            SELECT p.id AS product_id, p.name, p.price, p.stock, c.quantity,
                   (p.price * c.quantity) AS line_subtotal
            FROM cart_items c JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
            ORDER BY p.id
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]
