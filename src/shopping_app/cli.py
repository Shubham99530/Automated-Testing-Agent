from __future__ import annotations

import argparse
import json

from agent.runner import AgenticTestRunner
from app import ShoppingPlatform


def main() -> None:
    parser = argparse.ArgumentParser(description="Agentic shopping promotion testing prototype")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run-test", help="run a natural-language test case")
    run_parser.add_argument("test_case", help="Natural-language test case text")
    run_parser.add_argument("--db", default="shopping_agentic.db")

    reset_parser = subparsers.add_parser("reset-db", help="reset database")
    reset_parser.add_argument("--db", default="shopping_agentic.db")

    args = parser.parse_args()

    if args.command == "run-test":
        runner = AgenticTestRunner(db_path=args.db)
        try:
            report = runner.run_test_case(args.test_case)
            print(json.dumps(report, indent=2))
        finally:
            runner.close()
    elif args.command == "reset-db":
        platform = ShoppingPlatform(db_path=args.db)
        try:
            result = platform.testing.reset_database()
            print(json.dumps(result, indent=2))
        finally:
            platform.close()


if __name__ == "__main__":
    main()
