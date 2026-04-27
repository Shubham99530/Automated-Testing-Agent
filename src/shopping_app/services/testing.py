from __future__ import annotations

import json
import uuid
from typing import Any, Dict

from db import Database
from exceptions import AssertionFailedError
from services.pricing import PricingService


class TestSupportService:
    def __init__(self, db: Database) -> None:
        self.db = db
        self.pricing = PricingService(db)

    def new_run_id(self) -> str:
        return f"run_{uuid.uuid4().hex[:10]}"

    def reset_database(self) -> Dict[str, Any]:
        with self.db.transaction() as conn:
            for table in [
                "order_items",
                "orders",
                "promotion_products",
                "promotions",
                "cart_items",
                "products",
                "sellers",
                "users",
                "test_reports",
            ]:
                conn.execute(f"DELETE FROM {table}")
        return {"success": True, "database_reset": True}

    def teardown_test_data(self, test_tag: str) -> Dict[str, Any]:
        with self.db.transaction() as conn:
            conn.execute(
                "DELETE FROM order_items WHERE order_id IN (SELECT id FROM orders WHERE test_tag = ?)",
                (test_tag,),
            )
            conn.execute("DELETE FROM orders WHERE test_tag = ?", (test_tag,))
            conn.execute(
                "DELETE FROM promotion_products WHERE promotion_id IN (SELECT id FROM promotions WHERE test_tag = ?)",
                (test_tag,),
            )
            conn.execute("DELETE FROM promotions WHERE test_tag = ?", (test_tag,))
            conn.execute(
                "DELETE FROM cart_items WHERE user_id IN (SELECT id FROM users WHERE test_tag = ?)",
                (test_tag,),
            )
            conn.execute("DELETE FROM products WHERE test_tag = ?", (test_tag,))
            conn.execute("DELETE FROM sellers WHERE test_tag = ?", (test_tag,))
            conn.execute("DELETE FROM users WHERE test_tag = ?", (test_tag,))
        return {"success": True, "test_tag": test_tag, "teardown_complete": True}

    def assert_expected_total(self, user_id: int, expected_total: float) -> Dict[str, Any]:
        pricing = self.pricing.calculate_cart(user_id)
        actual = round(pricing["final_total"], 2)
        expected = round(expected_total, 2)
        if actual != expected:
            raise AssertionFailedError(f"expected total {expected}, got {actual}")
        return {"success": True, "expected_total": expected, "actual_total": actual}

    def assert_discount_applied(self, user_id: int, promotion_name: str) -> Dict[str, Any]:
        pricing = self.pricing.calculate_cart(user_id)
        found = promotion_name in pricing["cart_promotions"] or any(
            promotion_name in line["applied_promotions"] for line in pricing["lines"]
        )
        if not found:
            raise AssertionFailedError(f"promotion '{promotion_name}' was not applied")
        return {"success": True, "promotion_name": promotion_name, "applied": True}

    def save_report(self, run_id: str, test_case_text: str, status: str, report: Dict[str, Any]) -> None:
        with self.db.transaction() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO test_reports (run_id, test_case_text, status, report_json) VALUES (?, ?, ?, ?)",
                (run_id, test_case_text, status, json.dumps(report, indent=2)),
            )
