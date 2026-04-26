# Agentic Testing Prototype for E-Commerce Promotions

## Project Overview

This project is a prototype built for an assessment on **AI/Agentic Testing**.

The core assessment problem is to design a solution where an AI agent can take a **natural-language test case** and move toward **direct test execution**, including:

- understanding the test case
- identifying required setup
- executing the test steps
- validating results
- performing tear-down / cleanup
- reporting pass, fail, or unsupported capability

To make the demo practical and controllable, this project uses a **simplified Python + SQLite shopping platform** instead of a full production e-commerce system.

---

## Assessment Goal

The assessment asks for an AI/Agentic solution for:

- **Direct Test-Case Text to Test-Execution**
- **Setup and Tear-down automation**
- especially for **catalog discounts**, **cart discounts**, and **promotions**

The final assessment presentation is expected to include:

- live demo of the working solution
- architecture deep dive
- requirement document
- design document
- test case document
- topics explored and studied while creating the solution

---

## Why This Prototype Exists

Building a real production-grade shopping platform is outside the scope of this assessment.

So this project intentionally uses a **controlled sandbox system** to demonstrate the key idea:

> A natural-language test case can be interpreted by an AI agent and executed through controlled tools/functions over a shopping system.

This approach keeps the demo:

- simple
- explainable
- repeatable
- safe to reset
- easy to extend

It also allows us to later explain how the same architecture can be extended to:

- legacy systems
- API-based platforms
- larger shopping platforms
- UI-driven test environments

---

## Current Project Scope

The project currently includes a basic **CLI + SQLite shopping application** with support for:

- user registration/login
- seller registration/login
- seller product creation
- seller stock updates
- product listing
- cart management
- wallet balance
- checkout

The current application is implemented in Python and uses SQLite for persistence.

---

## Current Features

### User Features
- Register as a user
- Login as a user
- View products
- Add products to cart
- Remove products from cart
- View cart
- Add money to wallet
- Checkout

### Seller Features
- Register as a seller
- Login as a seller
- Add products
- View own products
- Update stock

### Database Features
- Persistent storage using SQLite
- Tables for:
  - `users`
  - `sellers`
  - `products`
  - `cart_items`

---

## Current Limitations

The current version is **not yet sufficient** for the actual assignment target.

Missing capabilities include:

- no catalog discounts
- no cart discounts
- no promotions
- no coupons
- no explicit setup/tear-down framework
- no order history tables
- no agent execution framework
- no structured test-case parser
- no domain-specific testing tools yet
- no concurrency handling / locking strategy
- no proper service-layer separation from CLI in some places

This means the current code is a **foundation**, not the final solution.

---

## Project Architecture (Current)

### High-Level Flow

```mermaid
flowchart TD
    A[User / Seller via CLI] --> B[Python ShoppingApp]
    B --> C[User Functions]
    B --> D[Seller Functions]
    B --> E[Cart / Checkout Logic]
    C --> F[(SQLite Database)]
    D --> F
    E --> F
```

### Current Database Structure

```mermaid
erDiagram
    USERS {
        int id PK
        string username
        int age
        string gender
        string password
        float wallet
    }

    SELLERS {
        int id PK
        string username
        int age
        string gender
        string password
    }

    PRODUCTS {
        int id PK
        int seller_id FK
        string name
        float price
        int stock
    }

    CART_ITEMS {
        int id PK
        int user_id FK
        int product_id FK
        int quantity
    }

    SELLERS ||--o{ PRODUCTS : adds
    USERS ||--o{ CART_ITEMS : owns
    PRODUCTS ||--o{ CART_ITEMS : appears_in
```

---

## Planned Direction

The shopping platform will be extended so that it becomes useful for **agentic testing**.

### Planned backend improvements
- refactor business logic into reusable service functions
- reduce dependence on interactive `input()`-based methods
- add promotion and discount models
- add setup/tear-down utilities
- add order and order-item tables
- improve testability and agent integration

### Planned AI/Agent improvements
A LangChain-based agent is planned, but only after the shopping platform is ready enough.

The future agent should be able to:

1. read a natural-language test case
2. understand required setup
3. map the request to supported tools/functions
4. execute the test
5. validate the result
6. perform teardown
7. generate a report

The agent must also follow strict boundaries:

- it should only use approved tools/functions
- it should not hallucinate unsupported features
- it should explicitly fail when required capability is missing
- it should generate honest reports and recommendations

---

## Design Principles

This project follows these important design principles:

### 1. Controlled tool usage
The future AI agent should only operate through approved, explicit tools.

### 2. Honest failure handling
If a requested feature is not implemented, the agent must say so clearly instead of inventing behavior.

### 3. Isolation and safety
Testing should ideally run in a controlled environment with a sandbox database or resettable state.

### 4. Practicality over flashiness
The goal is not to build a giant framework. The goal is to build a defensible prototype that clearly demonstrates the assessment objective.

### 5. Architecture first, agent second
The shopping platform must first become testable and capable enough before the LangChain agent is added.

---

## Proposed Future Tooling for the Agent

The future agent should primarily use **domain/testing tools**, such as:

- `create_user`
- `create_seller`
- `create_product`
- `add_to_cart`
- `remove_from_cart`
- `view_cart`
- `checkout`
- `create_discount`
- `delete_discount`
- `create_promotion`
- `delete_promotion`
- `reset_test_data`
- `query_wallet`
- `query_stock`
- `assert_discount_applied`
- `assert_expected_total`
- `generate_test_report`

Secondary utility tools may include:

- reading code
- reading test case files
- generating reports
- running controlled test scripts
- creating temporary test artifacts where explicitly allowed

---

## Project Roadmap

### Phase 1: Build the shopping foundation
- create working CLI + SQLite shopping application
- validate user, seller, cart, and checkout flows
- seed demo data

### Phase 2: Refactor for testability
- extract business logic into non-interactive service methods
- make the application easier to call programmatically
- improve database structure

### Phase 3: Add promotion/discount support
- catalog discount support
- cart discount support
- promotion setup and tear-down support
- better validation capabilities

### Phase 4: Add agentic testing layer
- natural-language test-case input
- planning and tool mapping
- controlled execution
- result verification
- teardown and reporting

### Phase 5: Demo and assessment preparation
- live walkthrough
- architecture slides
- design document
- requirement document
- test case document
- explored topics and learnings

---

## Running the Current Shopping App

If your main application file is `main.py`, run:

```bash
python main.py
```

This starts the CLI-based shopping system.

---

## Running Demo/Seed Scripts

A separate demo script can be used to:

- populate the database
- create sellers and products
- create a user
- add items to cart
- run checkout
- verify the shopping flow works

Example:

```bash
python demo_run_shopping.py main.py
```

---

## Suggested Next Steps

The best next engineering steps are:

1. refactor the current shopping code into a cleaner service layer
2. add order history tables
3. add discount/promotion entities and logic
4. define the future agent tool set
5. implement the LangChain agent only after the backend is ready

---

## Important Note

This project is a **prototype for assessment purposes**, not a production-ready commerce system.

The demo system is intentionally simplified so the focus stays on the real assignment problem:

> AI/Agentic testing with natural-language test cases, setup/tear-down handling, and controlled execution.

---

## Authoring Intent

This project is being built with an intentionally blunt engineering mindset:

- no fake claims
- no pretending unsupported features exist
- no unnecessary complexity without purpose
- no agent hype without actual backend capability

The goal is to build something that is:

- technically honest
- demonstrable
- extensible
- defensible in presentation
