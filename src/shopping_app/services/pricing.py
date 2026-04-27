from __future__ import annotations

from typing import Any, Dict, List

from db import Database


class PricingService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def calculate_cart(self, user_id: int) -> Dict[str, Any]:
        items = self.db.conn.execute(
            """
            SELECT p.id AS product_id, p.name, p.price, p.stock, c.quantity
            FROM cart_items c JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ? ORDER BY p.id
            """,
            (user_id,),
        ).fetchall()
        lines: List[Dict[str, Any]] = []
        subtotal = 0.0
        discount_total = 0.0
        active_promotions = self._load_active_promotions()

        for item in items:
            line_subtotal = float(item["price"]) * int(item["quantity"])
            line_discount = 0.0
            applied_promotions: List[str] = []
            for promo in active_promotions:
                if promo["promotion_type"] != "catalog":
                    continue
                if int(item["product_id"]) not in promo["product_ids"]:
                    continue
                discount = self._compute_discount(line_subtotal, promo["discount_type"], float(promo["value"]))
                line_discount += discount
                applied_promotions.append(promo["name"])
            line_total = max(0.0, line_subtotal - line_discount)
            subtotal += line_subtotal
            discount_total += line_discount
            lines.append(
                {
                    "product_id": int(item["product_id"]),
                    "name": item["name"],
                    "quantity": int(item["quantity"]),
                    "unit_price": float(item["price"]),
                    "line_subtotal": round(line_subtotal, 2),
                    "line_discount": round(line_discount, 2),
                    "line_total": round(line_total, 2),
                    "applied_promotions": applied_promotions,
                    "stock": int(item["stock"]),
                }
            )

        cart_discount = 0.0
        cart_promotion_names: List[str] = []
        discounted_subtotal = subtotal - discount_total
        for promo in active_promotions:
            if promo["promotion_type"] != "cart":
                continue
            if discounted_subtotal < float(promo["min_cart_value"]):
                continue
            discount = self._compute_discount(discounted_subtotal, promo["discount_type"], float(promo["value"]))
            cart_discount += discount
            cart_promotion_names.append(promo["name"])

        final_total = max(0.0, discounted_subtotal - cart_discount)
        discount_total += cart_discount
        return {
            "user_id": user_id,
            "lines": lines,
            "subtotal": round(subtotal, 2),
            "discount_total": round(discount_total, 2),
            "cart_level_discount": round(cart_discount, 2),
            "final_total": round(final_total, 2),
            "cart_promotions": cart_promotion_names,
        }

    def _load_active_promotions(self) -> List[Dict[str, Any]]:
        rows = self.db.conn.execute("SELECT * FROM promotions WHERE is_active = 1 ORDER BY id").fetchall()
        promotions: List[Dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            product_rows = self.db.conn.execute(
                "SELECT product_id FROM promotion_products WHERE promotion_id = ?",
                (item["id"],),
            ).fetchall()
            item["product_ids"] = [int(r["product_id"]) for r in product_rows]
            promotions.append(item)
        return promotions

    @staticmethod
    def _compute_discount(base_amount: float, discount_type: str, value: float) -> float:
        if discount_type == "percent":
            return round(base_amount * (value / 100.0), 2)
        return min(round(value, 2), round(base_amount, 2))
