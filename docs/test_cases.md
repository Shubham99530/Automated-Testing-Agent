# Test Case Document

## TC1 - Catalog discount happy path
**Input**: Create a 10% catalog discount on a product priced at 1000, add 2 quantity, verify 1800, checkout.

**Expected**:
- seller/user/product created
- catalog promotion created
- cart total = 1800
- discount marked as applied
- checkout succeeds
- teardown succeeds

## TC2 - Cart discount happy path
**Input**: Create a cart discount of Rs 100 above 1000, add 2 quantity for a product priced at 600, verify 1100, checkout.

**Expected**:
- subtotal = 1200
- cart discount = 100
- final total = 1100

## TC3 - Unsupported capability
**Input**: Create a coupon code SAVE10 and verify redemption during checkout.

**Expected**:
- no execution starts
- report status = unsupported
- reason clearly states coupon support is not implemented

## TC4 - Assertion failure
**Input**: Create a 10% catalog discount on a product priced at 1000, add 2 quantity, verify 1700.

**Expected**:
- execution reaches total assertion
- assertion fails because actual total is 1800
- report status = failed

## TC5 - Insufficient wallet or stock
**Execution style**: direct tool-driven test, not necessarily NL parser coverage.

**Expected**:
- checkout fails honestly with domain error
