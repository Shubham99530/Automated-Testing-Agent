from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List

from exceptions import UnsupportedCapabilityError


CAPABILITY_REGISTRY = {
    "create_user",
    "create_seller",
    "create_product",
    "add_wallet_funds",
    "create_promotion",
    "add_to_cart",
    "assert_expected_total",
    "assert_discount_applied",
    "checkout",
    "delete_promotion",
    "teardown_test_data",
}


WORD_TO_NUMBER = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}


@dataclass
class TestPlan:
    raw_text: str
    steps: List[Dict[str, Any]]
    unsupported_requests: List[str]


class TestCasePlanner:
    def create_plan(self, test_case_text: str) -> TestPlan:
        from dotenv import load_dotenv

        load_dotenv()
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            try:
                print("Using OpenAI planner...")
                return self._plan_with_openai(test_case_text)
            except Exception as exc:
                print(f"OpenAI planner failed: {type(exc).__name__}: {exc}")
                print("Falling back to rule-based planner.")
        return self._fallback_rule_based_plan(test_case_text)

    def _normalize_text(self, text: str) -> str:
        lower = text.lower()
        lower = lower.replace("producct", "product")
        lower = lower.replace("adds upto", "verify")
        lower = lower.replace("adds up to", "verify")
        lower = lower.replace("check if", "verify")
        lower = lower.replace("total price", "total")
        for word, value in WORD_TO_NUMBER.items():
            lower = re.sub(rf"\b{word}\b", str(value), lower)
        return lower

    def _fallback_rule_based_plan(self, text: str) -> TestPlan:
        lower = self._normalize_text(text)
        unsupported: List[str] = []
        if "coupon" in lower:
            unsupported.append("coupon support is not implemented in this prototype")
        if "buy one get one" in lower or "bogo" in lower:
            unsupported.append("BOGO promotions are not implemented in this prototype")

        percent_match = re.search(r"(\d+(?:\.\d+)?)\s*%", lower)
        rs_match = re.search(r"rs\.?\s*(\d+(?:\.\d+)?)", lower)
        product_price_match = re.search(r"product(?:\s+(?:with\s+)?price|\s+priced)?\s*(?:at)?\s*(\d+(?:\.\d+)?)", lower)
        quantity_match = re.search(r"(?:add|cart).*?(\d+)\s*(?:qty|quantity|quantities|units?|items?|them)", lower)
        expected_total_match = re.search(r"(?:verify|expect|total(?:\s+is|\s+should\s+be)?)\s*(\d+(?:\.\d+)?)", lower)

        product_price = float(product_price_match.group(1)) if product_price_match else 1000.0
        quantity = int(quantity_match.group(1)) if quantity_match else 1
        expected_total = float(expected_total_match.group(1)) if expected_total_match else None

        promotion_type = None
        if "catalog" in lower or ("discount" in lower and "product" in lower and "cart discount" not in lower):
            promotion_type = "catalog"
        elif "cart discount" in lower or "discount on cart" in lower or "cart total" in lower:
            promotion_type = "cart"

        discount_type = "percent" if percent_match else "flat" if rs_match else None
        discount_value = float(percent_match.group(1)) if percent_match else float(rs_match.group(1)) if rs_match else None
        min_cart_value = 0.0
        threshold_match = re.search(r"(?:min(?:imum)? cart(?: value)?|above|over)\s*(\d+(?:\.\d+)?)", lower)
        if threshold_match:
            min_cart_value = float(threshold_match.group(1))

        steps: List[Dict[str, Any]] = [
            {"tool": "create_seller", "args": {"username": "seller_demo", "age": 30, "gender": "M", "password": "pass123"}},
            {"tool": "create_user", "args": {"username": "user_demo", "age": 25, "gender": "F", "password": "pass123"}},
            {"tool": "add_wallet_funds", "args": {"target": "user", "amount": 5000}},
            {"tool": "create_product", "args": {"target": "seller", "name": "Demo Product", "price": product_price, "stock": 20}},
        ]
        if promotion_type and discount_type and discount_value is not None:
            promo_args: Dict[str, Any] = {
                "name": "AUTO_PROMO_1",
                "promotion_type": promotion_type,
                "discount_type": discount_type,
                "value": discount_value,
                "min_cart_value": min_cart_value,
            }
            if promotion_type == "catalog":
                promo_args["target_products"] = ["created_product"]
            steps.append({"tool": "create_promotion", "args": promo_args})
        elif "discount" in lower or "promotion" in lower:
            unsupported.append("promotion requested but parser could not identify a supported promotion shape; use 'catalog discount' or 'cart discount'")

        steps.append({"tool": "add_to_cart", "args": {"target": "user", "product_ref": "created_product", "quantity": quantity}})
        if expected_total is not None:
            steps.append({"tool": "assert_expected_total", "args": {"target": "user", "expected_total": expected_total}})
        if promotion_type and discount_type and discount_value is not None:
            steps.append({"tool": "assert_discount_applied", "args": {"target": "user", "promotion_name": "AUTO_PROMO_1"}})
        if "checkout" in lower:
            steps.append({"tool": "checkout", "args": {"target": "user"}})
        steps.append({"tool": "teardown_test_data", "args": {}})
        return TestPlan(raw_text=text, steps=steps, unsupported_requests=unsupported)

    def _plan_with_openai(self, text: str) -> TestPlan:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai package not installed") from exc

        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        schema = self._structured_output_schema()
        prompt = (
            "You are a constrained test planner for a shopping promotion testing prototype. "
            "Convert the natural-language test case into a JSON execution plan. "
            "Use only the allowed tools and only their supported argument shapes. "
            "If the request mentions unsupported capabilities such as coupons or BOGO, add them to unsupported_requests and do not invent a workaround. "
            "Prefer catalog promotion when the user describes a product-level percent discount and cart promotion only when the discount clearly applies to the cart. "
            "Normalize minor typos and number words where reasonable. "
            f"Allowed tools: {', '.join(sorted(CAPABILITY_REGISTRY))}. "
            f"Test case: {text}"
        )
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt,
            text={"format": {"type": "json_schema", "name": "test_plan", "schema": schema, "strict": True}},
        )
        parsed = json.loads(response.output_text)
        return TestPlan(raw_text=text, steps=parsed["steps"], unsupported_requests=parsed["unsupported_requests"])

    def _structured_output_schema(self) -> Dict[str, Any]:
        def obj(properties: Dict[str, Any], required: List[str]) -> Dict[str, Any]:
            return {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            }

        step_variants: List[Dict[str, Any]] = [
            obj(
                {
                    "tool": {"type": "string", "enum": ["create_seller"]},
                    "args": obj(
                        {
                            "username": {"type": "string"},
                            "age": {"type": "integer"},
                            "gender": {"type": "string", "enum": ["M", "F", "O"]},
                            "password": {"type": "string"},
                        },
                        ["username", "age", "gender", "password"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["create_user"]},
                    "args": obj(
                        {
                            "username": {"type": "string"},
                            "age": {"type": "integer"},
                            "gender": {"type": "string", "enum": ["M", "F", "O"]},
                            "password": {"type": "string"},
                        },
                        ["username", "age", "gender", "password"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["add_wallet_funds"]},
                    "args": obj(
                        {
                            "target": {"type": "string", "enum": ["user"]},
                            "amount": {"type": "number"},
                        },
                        ["target", "amount"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["create_product"]},
                    "args": obj(
                        {
                            "target": {"type": "string", "enum": ["seller"]},
                            "name": {"type": "string"},
                            "price": {"type": "number"},
                            "stock": {"type": "integer"},
                        },
                        ["target", "name", "price", "stock"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["create_promotion"]},
                    "args": obj(
                        {
                            "name": {"type": "string"},
                            "promotion_type": {"type": "string", "enum": ["catalog", "cart"]},
                            "discount_type": {"type": "string", "enum": ["percent", "flat"]},
                            "value": {"type": "number"},
                            "min_cart_value": {"type": "number"},
                            "target_products": {
                                "type": "array",
                                "items": {"type": "string", "enum": ["created_product"]},
                            },
                        },
                        ["name", "promotion_type", "discount_type", "value", "min_cart_value", "target_products"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["add_to_cart"]},
                    "args": obj(
                        {
                            "target": {"type": "string", "enum": ["user"]},
                            "product_ref": {"type": "string", "enum": ["created_product"]},
                            "quantity": {"type": "integer"},
                        },
                        ["target", "product_ref", "quantity"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["assert_expected_total"]},
                    "args": obj(
                        {
                            "target": {"type": "string", "enum": ["user"]},
                            "expected_total": {"type": "number"},
                        },
                        ["target", "expected_total"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["assert_discount_applied"]},
                    "args": obj(
                        {
                            "target": {"type": "string", "enum": ["user"]},
                            "promotion_name": {"type": "string"},
                        },
                        ["target", "promotion_name"],
                    ),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["checkout"]},
                    "args": obj({"target": {"type": "string", "enum": ["user"]}}, ["target"]),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["delete_promotion"]},
                    "args": obj({}, []),
                },
                ["tool", "args"],
            ),
            obj(
                {
                    "tool": {"type": "string", "enum": ["teardown_test_data"]},
                    "args": obj({}, []),
                },
                ["tool", "args"],
            ),
        ]

        return obj(
            {
                "steps": {"type": "array", "items": {"anyOf": step_variants}},
                "unsupported_requests": {"type": "array", "items": {"type": "string"}},
            },
            ["steps", "unsupported_requests"],
        )

    def validate_plan(self, plan: TestPlan) -> None:
        for step in plan.steps:
            tool_name = step.get("tool")
            if tool_name not in CAPABILITY_REGISTRY:
                raise UnsupportedCapabilityError(f"tool '{tool_name}' is not allowed")
