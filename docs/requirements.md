# Requirement Document

## Problem
Demonstrate agentic testing for shopping platform discount/promotion scenarios where a natural-language test case can be converted into executable setup, actions, validation, and teardown.

## In scope
- Test-case text to executable plan
- Controlled tool-based execution only
- Setup and teardown support
- Catalog discount and cart discount scenarios
- Honest unsupported-capability reporting
- Structured execution report

## Out of scope
- Full ecommerce implementation
- Production security
- Highly sophisticated NL planning
- Coupon ecosystems, campaign scheduling, or BOGO mechanics

## Functional requirements
1. System shall create test users, sellers, and products programmatically.
2. System shall support catalog promotions targeted to specific products.
3. System shall support cart promotions with threshold-based application.
4. System shall calculate pricing breakdown before checkout.
5. System shall persist orders and order items after checkout.
6. System shall expose setup and teardown utilities.
7. Agent shall only use approved tools.
8. Agent shall fail explicitly on unsupported requested capabilities.
9. System shall generate an execution report with step-level status.

## Non-functional requirements
- deterministic behavior for demo repeatability
- simple local execution using Python + SQLite
- architecture that separates CLI from business logic
- low framework complexity
