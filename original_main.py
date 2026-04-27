import sqlite3
from getpass import getpass


DB_NAME = "shopping.db"


class ShoppingApp:
    def __init__(self, db_name=DB_NAME):
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                password TEXT NOT NULL,
                wallet REAL NOT NULL DEFAULT 1000
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS sellers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                FOREIGN KEY (seller_id) REFERENCES sellers(id)
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cart_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                UNIQUE(user_id, product_id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        self.conn.commit()

    def close(self):
        self.conn.close()

    # ----------------------------
    # User methods
    # ----------------------------
    def register_user(self):
        print("\n--- User Registration ---")
        username = input("Enter username: ").strip()
        age = self.get_int_input("Enter age: ")
        gender = input("Enter gender: ").strip()
        password = getpass("Enter password: ")

        try:
            self.cursor.execute("""
                INSERT INTO users (username, age, gender, password)
                VALUES (?, ?, ?, ?)
            """, (username, age, gender, password))
            self.conn.commit()
            print("User registered successfully.\n")
        except sqlite3.IntegrityError:
            print("Username already exists.\n")

    def login_user(self):
        print("\n--- User Login ---")
        username = input("Enter username: ").strip()
        password = getpass("Enter password: ")

        self.cursor.execute("""
            SELECT * FROM users WHERE username = ? AND password = ?
        """, (username, password))
        user = self.cursor.fetchone()

        if user:
            print(f"Welcome, {user['username']}! Wallet balance: Rs. {user['wallet']:.2f}\n")
            self.user_menu(user["id"])
        else:
            print("Invalid username or password.\n")

    def user_menu(self, user_id):
        while True:
            print("\n--- User Menu ---")
            print("1. View products")
            print("2. Add product to cart")
            print("3. Remove product from cart")
            print("4. View cart")
            print("5. Add money to wallet")
            print("6. Checkout")
            print("7. Logout")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.view_products()
            elif choice == "2":
                self.add_to_cart(user_id)
            elif choice == "3":
                self.remove_from_cart(user_id)
            elif choice == "4":
                self.view_cart(user_id)
            elif choice == "5":
                self.add_money_to_wallet(user_id)
            elif choice == "6":
                self.checkout(user_id)
            elif choice == "7":
                print("Logged out.\n")
                break
            else:
                print("Invalid choice.")

    def add_money_to_wallet(self, user_id):
        amount = self.get_float_input("Enter amount to add: Rs. ")
        if amount <= 0:
            print("Amount must be greater than 0.")
            return

        self.cursor.execute("""
            UPDATE users SET wallet = wallet + ? WHERE id = ?
        """, (amount, user_id))
        self.conn.commit()
        print(f"Rs. {amount:.2f} added to wallet successfully.")

    # ----------------------------
    # Seller methods
    # ----------------------------
    def register_seller(self):
        print("\n--- Seller Registration ---")
        username = input("Enter seller username: ").strip()
        age = self.get_int_input("Enter age: ")
        gender = input("Enter gender: ").strip()
        password = getpass("Enter password: ")

        try:
            self.cursor.execute("""
                INSERT INTO sellers (username, age, gender, password)
                VALUES (?, ?, ?, ?)
            """, (username, age, gender, password))
            self.conn.commit()
            print("Seller registered successfully.\n")
        except sqlite3.IntegrityError:
            print("Seller username already exists.\n")

    def login_seller(self):
        print("\n--- Seller Login ---")
        username = input("Enter seller username: ").strip()
        password = getpass("Enter password: ")

        self.cursor.execute("""
            SELECT * FROM sellers WHERE username = ? AND password = ?
        """, (username, password))
        seller = self.cursor.fetchone()

        if seller:
            print(f"Welcome Seller, {seller['username']}!\n")
            self.seller_menu(seller["id"])
        else:
            print("Invalid seller username or password.\n")

    def seller_menu(self, seller_id):
        while True:
            print("\n--- Seller Menu ---")
            print("1. Add product")
            print("2. View my products")
            print("3. Update stock")
            print("4. Logout")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.add_product(seller_id)
            elif choice == "2":
                self.view_seller_products(seller_id)
            elif choice == "3":
                self.update_stock(seller_id)
            elif choice == "4":
                print("Logged out.\n")
                break
            else:
                print("Invalid choice.")

    def add_product(self, seller_id):
        print("\n--- Add Product ---")
        name = input("Enter product name: ").strip()
        price = self.get_float_input("Enter product price: Rs. ")
        stock = self.get_int_input("Enter stock quantity: ")

        if price <= 0 or stock < 0:
            print("Invalid price or stock.")
            return

        self.cursor.execute("""
            INSERT INTO products (seller_id, name, price, stock)
            VALUES (?, ?, ?, ?)
        """, (seller_id, name, price, stock))
        self.conn.commit()
        print("Product added successfully.")

    def view_seller_products(self, seller_id):
        self.cursor.execute("""
            SELECT id, name, price, stock
            FROM products
            WHERE seller_id = ?
        """, (seller_id,))
        products = self.cursor.fetchall()

        if not products:
            print("You have not added any products yet.")
            return

        print("\n--- My Products ---")
        for product in products:
            print(
                f"ID: {product['id']} | "
                f"Name: {product['name']} | "
                f"Price: Rs. {product['price']:.2f} | "
                f"Stock: {product['stock']}"
            )

    def update_stock(self, seller_id):
        self.view_seller_products(seller_id)
        product_id = self.get_int_input("Enter product ID to update stock: ")
        new_stock = self.get_int_input("Enter new stock quantity: ")

        self.cursor.execute("""
            UPDATE products
            SET stock = ?
            WHERE id = ? AND seller_id = ?
        """, (new_stock, product_id, seller_id))

        if self.cursor.rowcount == 0:
            print("Product not found or does not belong to you.")
        else:
            self.conn.commit()
            print("Stock updated successfully.")

    # ----------------------------
    # Product/cart methods
    # ----------------------------
    def view_products(self):
        self.cursor.execute("""
            SELECT p.id, p.name, p.price, p.stock, s.username AS seller_name
            FROM products p
            JOIN sellers s ON p.seller_id = s.id
            ORDER BY p.id
        """)
        products = self.cursor.fetchall()

        if not products:
            print("No products available.")
            return

        print("\n--- Available Products ---")
        for product in products:
            print(
                f"ID: {product['id']} | "
                f"Name: {product['name']} | "
                f"Price: Rs. {product['price']:.2f} | "
                f"Stock: {product['stock']} | "
                f"Seller: {product['seller_name']}"
            )

    def add_to_cart(self, user_id):
        self.view_products()
        product_id = self.get_int_input("Enter product ID to add to cart: ")
        quantity = self.get_int_input("Enter quantity: ")

        if quantity <= 0:
            print("Quantity must be greater than 0.")
            return

        self.cursor.execute("""
            SELECT * FROM products WHERE id = ?
        """, (product_id,))
        product = self.cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        self.cursor.execute("""
            SELECT quantity FROM cart_items
            WHERE user_id = ? AND product_id = ?
        """, (user_id, product_id))
        existing = self.cursor.fetchone()

        current_cart_qty = existing["quantity"] if existing else 0
        total_requested = current_cart_qty + quantity

        if total_requested > product["stock"]:
            print("Not enough stock available.")
            return

        if existing:
            self.cursor.execute("""
                UPDATE cart_items
                SET quantity = quantity + ?
                WHERE user_id = ? AND product_id = ?
            """, (quantity, user_id, product_id))
        else:
            self.cursor.execute("""
                INSERT INTO cart_items (user_id, product_id, quantity)
                VALUES (?, ?, ?)
            """, (user_id, product_id, quantity))

        self.conn.commit()
        print("Product added to cart successfully.")

    def remove_from_cart(self, user_id):
        self.view_cart(user_id)
        product_id = self.get_int_input("Enter product ID to remove from cart: ")
        quantity = self.get_int_input("Enter quantity to remove: ")

        if quantity <= 0:
            print("Quantity must be greater than 0.")
            return

        self.cursor.execute("""
            SELECT quantity FROM cart_items
            WHERE user_id = ? AND product_id = ?
        """, (user_id, product_id))
        item = self.cursor.fetchone()

        if not item:
            print("Product not found in cart.")
            return

        if quantity >= item["quantity"]:
            self.cursor.execute("""
                DELETE FROM cart_items
                WHERE user_id = ? AND product_id = ?
            """, (user_id, product_id))
            print("Item removed completely from cart.")
        else:
            self.cursor.execute("""
                UPDATE cart_items
                SET quantity = quantity - ?
                WHERE user_id = ? AND product_id = ?
            """, (quantity, user_id, product_id))
            print("Item quantity reduced in cart.")

        self.conn.commit()

    def view_cart(self, user_id):
        self.cursor.execute("""
            SELECT p.id, p.name, p.price, c.quantity,
                   (p.price * c.quantity) AS subtotal
            FROM cart_items c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
        """, (user_id,))
        items = self.cursor.fetchall()

        if not items:
            print("Your cart is empty.")
            return

        total = 0
        print("\n--- Your Cart ---")
        for item in items:
            print(
                f"Product ID: {item['id']} | "
                f"Name: {item['name']} | "
                f"Price: Rs. {item['price']:.2f} | "
                f"Quantity: {item['quantity']} | "
                f"Subtotal: Rs. {item['subtotal']:.2f}"
            )
            total += item["subtotal"]

        print(f"Total Cart Value: Rs. {total:.2f}")

    def checkout(self, user_id):
        self.cursor.execute("""
            SELECT p.id, p.name, p.price, p.stock, c.quantity,
                   (p.price * c.quantity) AS subtotal
            FROM cart_items c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
        """, (user_id,))
        items = self.cursor.fetchall()

        if not items:
            print("Your cart is empty.")
            return

        total = 0
        for item in items:
            if item["quantity"] > item["stock"]:
                print(f"Checkout failed: Not enough stock for {item['name']}.")
                return
            total += item["subtotal"]

        self.cursor.execute("SELECT wallet FROM users WHERE id = ?", (user_id,))
        wallet = self.cursor.fetchone()["wallet"]

        if wallet < total:
            print(f"Insufficient wallet balance. Needed Rs. {total:.2f}, available Rs. {wallet:.2f}")
            return

        # Deduct stock
        for item in items:
            self.cursor.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE id = ?
            """, (item["quantity"], item["id"]))

        # Deduct wallet
        self.cursor.execute("""
            UPDATE users
            SET wallet = wallet - ?
            WHERE id = ?
        """, (total, user_id))

        # Clear cart
        self.cursor.execute("""
            DELETE FROM cart_items WHERE user_id = ?
        """, (user_id,))

        self.conn.commit()
        print(f"Checkout successful. Total paid: Rs. {total:.2f}")

    # ----------------------------
    # Utility methods
    # ----------------------------
    @staticmethod
    def get_int_input(prompt):
        while True:
            try:
                return int(input(prompt).strip())
            except ValueError:
                print("Please enter a valid integer.")

    @staticmethod
    def get_float_input(prompt):
        while True:
            try:
                return float(input(prompt).strip())
            except ValueError:
                print("Please enter a valid number.")

    def main_menu(self):
        while True:
            print("\n===== Shopping CLI =====")
            print("1. Register as User")
            print("2. Login as User")
            print("3. Register as Seller")
            print("4. Login as Seller")
            print("5. Exit")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.register_user()
            elif choice == "2":
                self.login_user()
            elif choice == "3":
                self.register_seller()
            elif choice == "4":
                self.login_seller()
            elif choice == "5":
                print("Exiting application.")
                break
            else:
                print("Invalid choice. Try again.")


if __name__ == "__main__":
    app = ShoppingApp()
    try:
        app.main_menu()
    finally:
        app.close()