# Agentic Testing Prototype for Shopping Promotions

This project is a focused prototype for **agentic testing** of shopping platform promotion scenarios.

## What it is
A constrained Python + SQLite system that demonstrates:
- natural-language test case input
- controlled planning into approved tools
- setup and teardown
- execution against a shopping sandbox
- validation and honest failure reporting

## What it is not
- not a full ecommerce system
- not a general autonomous QA framework
- not a production promotion engine

## Supported business capabilities
- create users and sellers
- create products
- add wallet funds
- add items to cart
- catalog discounts
- cart discounts
- calculate pricing with discount breakdown
- checkout with order persistence
- teardown tagged test data

## Explicitly unsupported in this prototype
- coupons
- BOGO / buy-one-get-one promotions
- promotion stacking rules beyond simple additive catalog + cart flow
- seller-specific promotion policies
- promo schedules / dates / audience segments
- complex natural language parsing coverage

## Project structure
- `src/shopping_app/app.py` - application composition root
- `src/shopping_app/db.py` - SQLite schema and DB helper
- `src/shopping_app/services/` - business and testing services
- `src/shopping_app/agent/planner.py` - constrained planner and capability registry
- `src/shopping_app/agent/runner.py` - end-to-end execution engine
- `src/shopping_app/cli.py` - CLI entrypoint
- `docs/` - requirement/design/test cases/presentation notes
- `tests/` - smoke checks

## Quick start
```bash
pip install -r requirements.txt
python  cli.py reset-db --db demo.db
python  cli.py run-test "Create a 10% catalog discount on a product priced at 1000, add 2 quantity, verify 1800, checkout" --db demo.db
```

## Notes about OpenAI
The planner supports an OpenAI-backed path **if** `OPENAI_API_KEY` is present. Otherwise it falls back to a deterministic rule-based parser. This is intentional so the demo can still run offline.

