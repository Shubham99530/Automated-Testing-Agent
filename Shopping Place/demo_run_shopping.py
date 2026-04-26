
"""
demo_run_shopping.py

This script uses the ShoppingApp class from your shopping app file
(e.g. shopping.py or main.py) to:
- reset demo data
- create 2 sellers
- create 3 products for each seller
- create 1 user
- add random products to the user's cart
- run checkout
- print a final database snapshot

Expected:
- Your shopping app file should define: class ShoppingApp
- Default DB file should be: shopping.db

Usage examples:
    python demo_run_shopping.py
    python demo_run_shopping.py shopping.py
    python demo_run_shopping.py main.py
"""

import sys
import os
import random
import importlib.util


DEFAULT_APP_FILE_CANDIDATES = ["shopping.py", "main.py", "shopping_cli.py"]


def load_shopping_app_class(app_file_path=None):
    if app_file_path is None:
        for candidate in DEFAULT_APP_FILE_CANDIDATES:
            if os.path.exists(candidate):
                app_file_path = candidate
                break

    if app_file_path is None or not os.path.exists(app_file_path):
        raise FileNotFoundError(
            "Could not find shopping app file. Pass it explicitly, e.g.:\n"
            "python demo_run_shopping.py shopping.py"
        )

    module_name = "shopping_app_module"
    spec = importlib.util.spec_from_file_location(module_name, app_file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    if not hasattr(module, "ShoppingApp"):
        raise AttributeError(
            f"{app_file_path} does not contain a class named ShoppingApp."
        )

    return module.ShoppingApp, app_file_path


def reset_demo_data(app):
    app.cursor.execute("DELETE FROM cart_items")
    app.cursor.execute("DELETE FROM products")
    app.cursor.execute("DELETE FROM users")
    app.cursor.execute("DELETE FROM sellers")
    app.conn.commit()


def create_seller(app, username, age, gender, password):
    app.cursor.execute("""
        INSERT INTO sellers (username, age, gender, password)
        VALUES (?, ?, ?, ?)
    """, (username, age, gender, password))
    app.conn.commit()
    return app.cursor.lastrowid


def create_user(app, username, age, gender, password, wallet=10000):
    app.cursor.execute("""
        INSERT INTO users (username, age, gender, password, wallet)
        VALUES (?, ?, ?, ?, ?)
    """, (username, age, gender, password, wallet))
    app.conn.commit()
    return app.cursor.lastrowid


def create_product(app, seller_id, name, price, stock):
    app.cursor.execute("""
        INSERT INTO products (seller_id, name, price, stock)
        VALUES (?, ?, ?, ?)
    """, (seller_id, name, price, stock))
    app.conn.commit()
    return app.cursor.lastrowid


def add_to_cart_direct(app, user_id, product_id, quantity):
    app.cursor.execute("""
        SELECT id, stock FROM products WHERE id = ?
    """, (product_id,))
    product = app.cursor.fetchone()

    if not product:
        raise ValueError(f"Product with id {product_id} not found.")

    app.cursor.execute("""
        SELECT quantity FROM cart_items
        WHERE user_id = ? AND product_id = ?
    """, (user_id, product_id))
    existing = app.cursor.fetchone()

    current_qty = existing["quantity"] if existing else 0
    if current_qty + quantity > product["stock"]:
        raise ValueError(
            f"Cannot add product {product_id}: requested {current_qty + quantity}, stock is {product['stock']}"
        )

    if existing:
        app.cursor.execute("""
            UPDATE cart_items
            SET quantity = quantity + ?
            WHERE user_id = ? AND product_id = ?
        """, (quantity, user_id, product_id))
    else:
        app.cursor.execute("""
            INSERT INTO cart_items (user_id, product_id, quantity)
            VALUES (?, ?, ?)
        """, (user_id, product_id, quantity))

    app.conn.commit()


def print_snapshot(app):
    print("\n=== SELLERS ===")
    for row in app.cursor.execute("SELECT * FROM sellers ORDER BY id"):
        print(dict(row))

    print("\n=== PRODUCTS ===")
    for row in app.cursor.execute("""
        SELECT p.id, p.name, p.price, p.stock, s.username AS seller_name
        FROM products p
        JOIN sellers s ON p.seller_id = s.id
        ORDER BY p.id
    """):
        print(dict(row))

    print("\n=== USERS ===")
    for row in app.cursor.execute("""
        SELECT id, username, age, gender, wallet
        FROM users
        ORDER BY id
    """):
        print(dict(row))

    print("\n=== CART ITEMS ===")
    rows = list(app.cursor.execute("""
        SELECT *
        FROM cart_items
        ORDER BY id
    """))
    if rows:
        for row in rows:
            print(dict(row))
    else:
        print("No cart items left. Cart was cleared after checkout.")


def main():
    app_file_path = sys.argv[1] if len(sys.argv) > 1 else None
    ShoppingApp, resolved_path = load_shopping_app_class(app_file_path)

    print(f"Using shopping app file: {resolved_path}")
    app = ShoppingApp()

    try:
        random.seed()

        # Reset old demo data
        reset_demo_data(app)

        # Create sellers
        seller_1 = create_seller(app, "tech_bazaar", 34, "Male", "seller123")
        seller_2 = create_seller(app, "home_hub", 29, "Female", "seller123")

        # Create products
        product_ids = []
        product_ids.append(create_product(app, seller_1, "Wireless Mouse", 799.0, 20))
        product_ids.append(create_product(app, seller_1, "Mechanical Keyboard", 2499.0, 12))
        product_ids.append(create_product(app, seller_1, "USB-C Charger", 1199.0, 18))

        product_ids.append(create_product(app, seller_2, "Coffee Mug Set", 699.0, 25))
        product_ids.append(create_product(app, seller_2, "Table Lamp", 1599.0, 10))
        product_ids.append(create_product(app, seller_2, "Storage Basket", 499.0, 30))

        # Create user
        user_id = create_user(app, "demo_user", 24, "Male", "user123", wallet=10000)

        # Pick random products and add to cart
        chosen = random.sample(product_ids, k=random.randint(2, 4))
        print("\nAdding random products to cart:")
        for pid in chosen:
            qty = random.randint(1, 2)
            add_to_cart_direct(app, user_id, pid, qty)

            app.cursor.execute("SELECT name, price FROM products WHERE id = ?", (pid,))
            product = app.cursor.fetchone()
            print(f"- {product['name']} | Qty: {qty} | Price: Rs. {product['price']:.2f}")

        # View cart before checkout
        print("\nCart before checkout:")
        app.view_cart(user_id)

        # Run actual checkout logic from your app
        print("\nRunning checkout through ShoppingApp.checkout()...")
        app.checkout(user_id)

        # Final snapshot
        print_snapshot(app)

        print("\nDemo run completed successfully.")
        print("This both tests your shopping app logic and populates the DB with demo data.")

    finally:
        app.close()


if __name__ == "__main__":
    main()
