# Design Document

## Design choice summary
The prototype uses a narrow architecture because the assignment is about **credible agentic testing**, not generic AI autonomy.

## Layers
1. **DB layer**
   - SQLite schema
   - transaction helper
2. **Service layer**
   - users, sellers, catalog, cart, promotions, pricing, checkout, testing
3. **Agent planning layer**
   - converts natural language into a constrained plan
   - validates tool use against a capability registry
4. **Execution layer**
   - runs setup, action, validation, teardown
   - captures structured report
5. **CLI layer**
   - thin wrapper around services/runner

## Why service layer first
The original code mixed interactive I/O and business logic in the same methods. That is hostile to automation, brittle for testing, and the wrong abstraction for an agent.

## Promotion model
### Catalog discount
- applies to specific product IDs
- supports percent or flat discount

### Cart discount
- applies to cart total after catalog discounts
- supports threshold with `min_cart_value`
- supports percent or flat discount

## Pricing behavior
1. calculate line subtotals
2. apply catalog promotions to relevant lines
3. sum discounted subtotal
4. apply cart promotions against discounted subtotal
5. return pricing breakdown

## Controlled-agent philosophy
The agent is a planner plus tool orchestrator, not an autonomous actor. It cannot invent missing operations. It must reject unsupported requests.

## Known design limitations
- planner coverage is intentionally narrow
- promotion stacking is simplistic
- teardown is tag-based, not full transactional snapshot rollback
- authentication model is demo-grade only
