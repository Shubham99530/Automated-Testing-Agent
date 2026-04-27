from __future__ import annotations

import traceback
from typing import Any, Dict, List

from app import ShoppingPlatform
from exceptions import ShoppingAppError, UnsupportedCapabilityError
from agent.planner import TestCasePlanner


class AgenticTestRunner:
    def __init__(self, db_path: str = "shopping_agentic.db") -> None:
        self.platform = ShoppingPlatform(db_path)
        self.planner = TestCasePlanner()

    def close(self) -> None:
        self.platform.close()

    def run_test_case(self, test_case_text: str) -> Dict[str, Any]:
        run_id = self.platform.testing.new_run_id()
        test_tag = run_id
        plan = self.planner.create_plan(test_case_text)
        self.planner.validate_plan(plan)

        report: Dict[str, Any] = {
            "run_id": run_id,
            "test_case_text": test_case_text,
            "unsupported_requests": plan.unsupported_requests,
            "steps": [],
            "status": "passed",
        }
        if plan.unsupported_requests:
            report["status"] = "unsupported"
            self.platform.testing.save_report(run_id, test_case_text, report["status"], report)
            return report

        context: Dict[str, Any] = {"run_id": run_id, "test_tag": test_tag}
        for step in plan.steps:
            entry = {"tool": step["tool"], "args": step.get("args", {}), "status": "pending"}
            try:
                result = self._execute_step(step["tool"], step.get("args", {}), context)
                entry["status"] = "passed"
                entry["result"] = result
            except ShoppingAppError as exc:
                entry["status"] = "failed"
                entry["error"] = str(exc)
                report["status"] = "failed"
                report["steps"].append(entry)
                break
            except Exception as exc:
                entry["status"] = "failed"
                entry["error"] = f"unexpected error: {exc}"
                entry["traceback"] = traceback.format_exc()
                report["status"] = "failed"
                report["steps"].append(entry)
                break
            report["steps"].append(entry)
        self.platform.testing.save_report(run_id, test_case_text, report["status"], report)
        return report

    def _execute_step(self, tool: str, args: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        if tool == "create_seller":
            result = self.platform.sellers.create_seller(test_tag=context["test_tag"], **args)
            context["seller_id"] = result["seller_id"]
            return result
        if tool == "create_user":
            result = self.platform.users.create_user(test_tag=context["test_tag"], **args)
            context["user_id"] = result["user_id"]
            return result
        if tool == "add_wallet_funds":
            user_id = self._resolve_target_user(args, context)
            return self.platform.users.add_wallet_funds(user_id=user_id, amount=float(args["amount"]))
        if tool == "create_product":
            seller_id = context.get("seller_id")
            result = self.platform.catalog.create_product(
                seller_id=seller_id,
                name=args["name"],
                price=float(args["price"]),
                stock=int(args["stock"]),
                test_tag=context["test_tag"],
            )
            context["product_id"] = result["product_id"]
            return result
        if tool == "create_promotion":
            promotion_args = dict(args)
            if "target_products" in promotion_args:
                product_ids = [context["product_id"] if ref == "created_product" else ref for ref in promotion_args.pop("target_products")]
            else:
                product_ids = None
            result = self.platform.promotions.create_promotion(
                product_ids=product_ids,
                test_tag=context["test_tag"],
                **promotion_args,
            )
            context["promotion_id"] = result["promotion_id"]
            return result
        if tool == "add_to_cart":
            user_id = self._resolve_target_user(args, context)
            product_id = context["product_id"] if args.get("product_ref") == "created_product" else int(args["product_id"])
            return self.platform.cart.add_to_cart(user_id=user_id, product_id=product_id, quantity=int(args["quantity"]))
        if tool == "assert_expected_total":
            user_id = self._resolve_target_user(args, context)
            return self.platform.testing.assert_expected_total(user_id=user_id, expected_total=float(args["expected_total"]))
        if tool == "assert_discount_applied":
            user_id = self._resolve_target_user(args, context)
            return self.platform.testing.assert_discount_applied(user_id=user_id, promotion_name=args["promotion_name"])
        if tool == "checkout":
            user_id = self._resolve_target_user(args, context)
            return self.platform.checkout.checkout(user_id=user_id, test_tag=context["test_tag"])
        if tool == "delete_promotion":
            return self.platform.promotions.delete_promotion(int(context["promotion_id"]))
        if tool == "teardown_test_data":
            return self.platform.testing.teardown_test_data(test_tag=context["test_tag"])
        raise UnsupportedCapabilityError(f"tool '{tool}' is unsupported")

    @staticmethod
    def _resolve_target_user(args: Dict[str, Any], context: Dict[str, Any]) -> int:
        if args.get("target") == "user":
            return int(context["user_id"])
        raise UnsupportedCapabilityError("this prototype only supports target='user' for user-scoped actions")
