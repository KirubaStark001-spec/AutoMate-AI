
import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "automate.db")


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            part_name TEXT NOT NULL,
            category TEXT NOT NULL,
            brand TEXT NOT NULL,
            compatible_model TEXT NOT NULL,
            min_year INTEGER NOT NULL,
            max_year INTEGER NOT NULL,
            price REAL NOT NULL,
            stock INTEGER DEFAULT 0
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            part_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY (part_id) REFERENCES parts(id)
        )
    """)

    connection.commit()
    connection.close()


def save_vehicle(brand, model, year):
    connection = get_connection()

    connection.execute(
        "INSERT INTO vehicles (brand, model, year) VALUES (?, ?, ?)",
        (brand, model, year)
    )

    connection.commit()
    connection.close()


def get_compatible_parts(brand, model, year):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT id, part_name, category, price, stock
        FROM parts
        WHERE brand = ?
        AND compatible_model = ?
        AND ? BETWEEN min_year AND max_year
        AND stock > 0
    """, (brand, model, year))

    parts = cursor.fetchall()
    connection.close()

    return parts


def add_to_cart(part_id, quantity=1):
    connection = get_connection()

    connection.execute(
        "INSERT INTO cart (part_id, quantity) VALUES (?, ?)",
        (part_id, quantity)
    )

    connection.commit()
    connection.close()


def get_cart_items():
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            cart.id,
            parts.part_name,
            parts.category,
            parts.price,
            cart.quantity,
            (parts.price * cart.quantity) AS total
        FROM cart
        JOIN parts ON cart.part_id = parts.id
    """)

    items = cursor.fetchall()
    connection.close()

    return items
    

def remove_from_cart(cart_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM cart WHERE id = ?",
        (cart_id,)
    )

    connection.commit()
    connection.close()


def update_cart_quantity(cart_id, quantity):
    connection = get_connection()

    connection.execute(
        "UPDATE cart SET quantity = ? WHERE id = ?",
        (quantity, cart_id)
    )

    connection.commit()
    connection.close()


def create_users_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def create_user(name, email, password_hash):
    connection = get_connection()

    try:
        connection.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password_hash)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_user_by_email(email):
    connection = get_connection()

    cursor = connection.execute(
        "SELECT id, name, email, password, role FROM users WHERE email = ?",
        (email,)
    )

    user = cursor.fetchone()
    connection.close()

    return user


def add_cart_user_column():
    connection = get_connection()

    columns = connection.execute(
        "PRAGMA table_info(cart)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "user_id" not in column_names:
        connection.execute(
            "ALTER TABLE cart ADD COLUMN user_id INTEGER"
        )
        connection.commit()

    connection.close()


# USER-SPECIFIC CART FUNCTIONS

def add_to_cart(part_id, quantity, user_id):
    connection = get_connection()

    connection.execute(
        "INSERT INTO cart (part_id, quantity, user_id) VALUES (?, ?, ?)",
        (part_id, quantity, user_id)
    )

    connection.commit()
    connection.close()


def get_cart_items(user_id):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            cart.id,
            parts.part_name,
            parts.category,
            parts.price,
            cart.quantity,
            (parts.price * cart.quantity) AS total
        FROM cart
        JOIN parts ON cart.part_id = parts.id
        WHERE cart.user_id = ?
    """, (user_id,))

    items = cursor.fetchall()
    connection.close()

    return items


def remove_from_cart(cart_id, user_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM cart WHERE id = ? AND user_id = ?",
        (cart_id, user_id)
    )

    connection.commit()
    connection.close()


def update_cart_quantity(cart_id, quantity, user_id):
    connection = get_connection()

    connection.execute(
        "UPDATE cart SET quantity = ? WHERE id = ? AND user_id = ?",
        (quantity, cart_id, user_id)
    )

    connection.commit()
    connection.close()

# ORDER MANAGEMENT TABLES

def create_orders_tables():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT NOT NULL UNIQUE,
            user_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            part_id INTEGER NOT NULL,
            part_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (part_id) REFERENCES parts(id)
        )
    """)

    connection.commit()
    connection.close()


# PLACE ORDER FUNCTION

def place_order(user_id):
    import uuid

    connection = get_connection()

    try:
        cart_items = connection.execute("""
            SELECT
                cart.part_id,
                parts.part_name,
                cart.quantity,
                parts.price,
                parts.stock
            FROM cart
            JOIN parts ON cart.part_id = parts.id
            WHERE cart.user_id = ?
        """, (user_id,)).fetchall()

        if not cart_items:
            return False, "Your cart is empty."

        total_amount = 0

        for item in cart_items:
            if item[2] > item[4]:
                return False, f"Insufficient stock for {item[1]}."

            total_amount += item[2] * item[3]

        order_number = "ORD-" + uuid.uuid4().hex[:10].upper()

        cursor = connection.execute("""
            INSERT INTO orders
            (order_number, user_id, total_amount, status)
            VALUES (?, ?, ?, 'Pending')
        """, (order_number, user_id, total_amount))

        order_id = cursor.lastrowid

        for item in cart_items:
            part_id, part_name, quantity, price, stock = item

            connection.execute("""
                INSERT INTO order_items
                (order_id, part_id, part_name, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                part_id,
                part_name,
                quantity,
                price,
                quantity * price
            ))

            connection.execute("""
                UPDATE parts
                SET stock = stock - ?
                WHERE id = ?
            """, (quantity, part_id))

        connection.execute(
            "DELETE FROM cart WHERE user_id = ?",
            (user_id,)
        )

        connection.commit()

        return True, order_number

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# GET USER ORDERS

def get_user_orders(user_id):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            id,
            order_number,
            total_amount,
            status,
            created_at
        FROM orders
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    orders = cursor.fetchall()
    connection.close()

    return orders


# GET ORDER DETAILS

def get_order_items(order_id):
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            part_name,
            quantity,
            price,
            subtotal
        FROM order_items
        WHERE order_id = ?
    """, (order_id,))

    items = cursor.fetchall()
    connection.close()

    return items


# USER ROLE MANAGEMENT

def add_user_role_column():
    connection = get_connection()

    columns = connection.execute(
        "PRAGMA table_info(users)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "role" not in column_names:
        connection.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
        """)

    connection.commit()
    connection.close()


def make_user_admin(email):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE users
        SET role = 'admin'
        WHERE email = ?
    """, (email,))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    return updated > 0

from database.db import get_connection


def get_admin_stats():
    connection = get_connection()

    users = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    orders = connection.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    sales = connection.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM orders"
    ).fetchone()[0]

    connection.close()

    return {
        "total_users": users,
        "total_orders": orders,
        "total_sales": sales
    }


def get_all_orders():
    connection = get_connection()

    orders = connection.execute("""
        SELECT
            orders.id,
            orders.order_number,
            users.name,
            users.email,
            orders.total_amount,
            orders.status,
            orders.created_at
        FROM orders
        JOIN users ON orders.user_id = users.id
        ORDER BY orders.created_at DESC
    """).fetchall()

    connection.close()
    return orders


def update_order_status(order_id, status):
    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        return False

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE orders
        SET status = ?
        WHERE id = ?
    """, (status, order_id))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    return updated > 0
def get_all_users():
    connection = get_connection()

    users = connection.execute("""
        SELECT id, name, email, created_at, role
        FROM users
        ORDER BY created_at DESC
    """).fetchall()

    connection.close()
    return users

def add_product(part_name, category, brand, compatible_model,
                min_year, max_year, price, stock):
    connection = get_connection()

    connection.execute("""
        INSERT INTO parts
        (part_name, category, brand, compatible_model,
         min_year, max_year, price, stock)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (part_name, category, brand, compatible_model,
          min_year, max_year, price, stock))

    connection.commit()
    connection.close()


def get_all_products():
    connection = get_connection()

    products = connection.execute("""
        SELECT id, part_name, category, brand, compatible_model,
               min_year, max_year, price, stock
        FROM parts
        ORDER BY id DESC
    """).fetchall()

    connection.close()
    return products


def update_product(product_id, part_name, category, brand,
                   compatible_model, min_year, max_year, price, stock):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE parts
        SET part_name = ?, category = ?, brand = ?,
            compatible_model = ?, min_year = ?, max_year = ?,
            price = ?, stock = ?
        WHERE id = ?
    """, (part_name, category, brand, compatible_model,
          min_year, max_year, price, stock, product_id))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    return updated > 0


def delete_product(product_id):
    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM parts WHERE id = ?", (product_id,)
    )

    connection.commit()
    deleted = cursor.rowcount
    connection.close()

    return deleted > 0

