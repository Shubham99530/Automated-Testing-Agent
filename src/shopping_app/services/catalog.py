from __future__ import annotations

from typing import Any, Dict, List

from db import Database
from exceptions import NotFoundError, ValidationError


class CatalogService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create_product(self, seller_id: int, name: str, price: float, stock: int, test_tag: str | None = None) -> Dict[str, Any]:
        if price <= 0:
            raise ValidationError("price must be > 0")
        if stock < 0:
            raise ValidationError("stock cannot be negative")
        with self.db.transaction() as conn:
            cursor = conn.execute(
                "INSERT INTO products (seller_id, name, price, stock, test_tag) VALUES (?, ?, ?, ?, ?)",
                (seller_id, name, price, stock, test_tag),
            )
        return {"success": True, "product_id": cursor.lastrowid, "name": name, "price": price, "stock": stock}

    def update_stock(self, seller_id: int, product_id: int, new_stock: int) -> Dict[str, Any]:
        if new_stock < 0:
            raise ValidationError("new_stock cannot be negative")
        with self.db.transaction() as conn:
            cursor = conn.execute(
                "UPDATE products SET stock = ? WHERE id = ? AND seller_id = ?",
                (new_stock, product_id, seller_id),
            )
        if cursor.rowcount == 0:
            raise NotFoundError("product not found for seller")
        return {"success": True, "product_id": product_id, "new_stock": new_stock}

    def list_products(self) -> List[Dict[str, Any]]:
        rows = self.db.conn.execute(
            """
            SELECT p.id, p.name, p.price, p.stock, p.seller_id, s.username AS seller_name
            FROM products p JOIN sellers s ON p.seller_id = s.id
            ORDER BY p.id
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def get_product(self, product_id: int) -> Dict[str, Any]:
        row = self.db.conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            raise NotFoundError(f"product {product_id} not found")
        return dict(row)

    def get_stock(self, product_id: int) -> int:
        return int(self.get_product(product_id)["stock"])
