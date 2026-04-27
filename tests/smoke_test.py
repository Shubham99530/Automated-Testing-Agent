from shopping_app.agent.runner import AgenticTestRunner


def run_smoke() -> None:
    runner = AgenticTestRunner(db_path=":memory:")
    try:
        report = runner.run_test_case(
            "Create a 10% catalog discount on a product priced at 1000, add 2 quantity, verify 1800, checkout"
        )
        assert report["status"] == "passed", report

        unsupported = runner.run_test_case(
            "Create a coupon code SAVE10 and verify redemption during checkout"
        )
        assert unsupported["status"] == "unsupported", unsupported
        print("smoke tests passed")
    finally:
        runner.close()


if __name__ == "__main__":
    run_smoke()
