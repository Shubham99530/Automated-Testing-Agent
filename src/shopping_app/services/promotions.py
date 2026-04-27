from __future__ import annotations

from typing import Any, Dict, List, Sequence

from db import Database
from exceptions import NotFoundError, UnsupportedCapabilityError, ValidationError

SUPPORTED_PROMOTION_TYPES = {"catalog", "cart"}
SUPPORTED_DISCOUNT_TYPES = {"percent", "flat"}


class PromotionService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create_promotion(
        self,
        name: str,
        promotion_type: str,
        discount_type: str,
        value: float,
        product_ids: Sequence[int] | None = None,
        min_cart_value: float = 0,
        is_active: bool = True,
        test_tag: str | None = None,
    ) -> Dict[str, Any]:
        if promotion_type not in SUPPORTED_PROMOTION_TYPES:
            raise UnsupportedCapabilityError(f"unsupported promotion_type '{promotion_type}'")
        if discount_type not in SUPPORTED_DISCOUNT_TYPES:
            raise UnsupportedCapabilityError(f"unsupported discount_type '{discount_type}'")
        if value <= 0:
            raise ValidationError("promotion value must be > 0")
        if promotion_type == "catalog" and not product_ids:
            raise ValidationError("catalog promotion requires product_ids")
        if promotion_type == "cart" and product_ids:
            raise ValidationError("cart promotion cannot target specific products in this prototype")

        with self.db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO promotions (name, promotion_type, discount_type, value, min_cart_value, is_active, test_tag)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (name, promotion_type, discount_type, value, min_cart_value, int(is_active), test_tag),
            )
            promotion_id = cursor.lastrowid
            if promotion_type == "catalog":
                conn.executemany(
                    "INSERT INTO promotion_products (promotion_id, product_id) VALUES (?, ?)",
                    [(promotion_id, pid) for pid in product_ids or []],
                )
        return {
            "success": True,
            "promotion_id": promotion_id,
            "name": name,
            "promotion_type": promotion_type,
            "discount_type": discount_type,
            "value": value,
            "product_ids": list(product_ids or []),
            "min_cart_value": min_cart_value,
        }

    def deactivate_promotion(self, promotion_id: int) -> Dict[str, Any]:
        with self.db.transaction() as conn:
            cursor = conn.execute("UPDATE promotions SET is_active = 0 WHERE id = ?", (promotion_id,))
        if cursor.rowcount == 0:
            raise NotFoundError(f"promotion {promotion_id} not found")
        return {"success": True, "promotion_id": promotion_id, "is_active": False}

    def delete_promotion(self, promotion_id: int) -> Dict[str, Any]:
        with self.db.transaction() as conn:
            conn.execute("DELETE FROM promotion_products WHERE promotion_id = ?", (promotion_id,))
            cursor = conn.execute("DELETE FROM promotions WHERE id = ?", (promotion_id,))
        if cursor.rowcount == 0:
            raise NotFoundError(f"promotion {promotion_id} not found")
        return {"success": True, "promotion_id": promotion_id, "deleted": True}

    def list_active_promotions(self) -> List[Dict[str, Any]]:
        rows = self.db.conn.execute(
            "SELECT * FROM promotions WHERE is_active = 1 ORDER BY id"
        ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            if item["promotion_type"] == "catalog":
                product_rows = self.db.conn.execute(
                    "SELECT product_id FROM promotion_products WHERE promotion_id = ?",
                    (item["id"],),
                ).fetchall()
                item["product_ids"] = [int(r["product_id"]) for r in product_rows]
            else:
                item["product_ids"] = []
            result.append(item)
        return result
