# Presentation Notes

## Key story
We intentionally did **not** build a full ecommerce platform. That would waste time and dilute the assignment. Instead, we built a controlled shopping sandbox specifically to demonstrate agentic testing for promotion scenarios.

## Architecture message
The important architecture move was pulling business logic out of interactive CLI code and turning it into explicit services and tools.

## Honest limitation message
The prototype supports catalog and cart discounts only. It explicitly rejects coupon or BOGO tests instead of faking them.

## Demo flow suggestion
1. reset DB
2. run catalog discount happy path
3. show generated report
4. run unsupported coupon scenario
5. show honest unsupported response
6. explain how the same orchestration model maps to larger systems via adapter tools
