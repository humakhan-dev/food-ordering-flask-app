"""
Online Food Ordering Web Application
=====================================
A beginner-to-intermediate Flask web app that allows users to
browse food items, manage a cart, and place orders.

Author: Generated for GitHub Portfolio
Stack: Python (Flask), SQLite, Bootstrap 5, Jinja2
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

# ─── App Configuration ────────────────────────────────────────────────────────

app = Flask(__name__)
app.secret_key = "your_secret_key_change_in_production"  # Required for session/flash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# ─── Database Helpers ─────────────────────────────────────────────────────────

def get_db():
    """Open and return a database connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name
    return conn


def init_db():
    """Initialize the database: create tables and seed sample food data."""
    conn = get_db()
    cursor = conn.cursor()

    # Create the foods table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS foods (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            price    REAL    NOT NULL,
            image    TEXT    NOT NULL,
            category TEXT    DEFAULT 'Main'
        )
    """)

    # Create the orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT   NOT NULL,
            address      TEXT    NOT NULL,
            total        REAL    NOT NULL,
            created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create the order_items table (links orders ↔ foods)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id  INTEGER NOT NULL,
            food_id   INTEGER NOT NULL,
            food_name TEXT    NOT NULL,
            price     REAL    NOT NULL,
            quantity  INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (food_id)  REFERENCES foods(id)
        )
    """)

    # Seed sample food data only if the table is empty
    cursor.execute("SELECT COUNT(*) FROM foods")
    if cursor.fetchone()[0] == 0:
        sample_foods = [
            ("Margherita Pizza",    12.99, "https://images.unsplash.com/photo-1604382354936-07c5d9983bd3?w=400", "Pizza"),
            ("Pepperoni Pizza",     14.99, "https://images.unsplash.com/photo-1628840042765-356cda07504e?w=400", "Pizza"),
            ("Classic Burger",      9.99,  "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400", "Burger"),
            ("BBQ Bacon Burger",    11.99, "https://images.unsplash.com/photo-1553979459-d2229ba7433b?w=400", "Burger"),
            ("Veggie Wrap",         8.49,  "https://images.unsplash.com/photo-1600850056064-a8b380df8395?w=400", "Wraps"),
            ("Chicken Caesar Wrap", 10.49, "https://images.unsplash.com/photo-1633352615955-9f8e3a8b6f2e?w=400", "Wraps"),
            ("Spaghetti Bolognese", 13.49, "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=400", "Pasta"),
            ("Penne Arrabbiata",    11.49, "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=400", "Pasta"),
            ("Greek Salad",         7.99,  "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400", "Salads"),
            ("Caesar Salad",        8.99,  "https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400", "Salads"),
            ("Mango Smoothie",      5.49,  "https://images.unsplash.com/photo-1623065422902-30a2d299bbe4?w=400", "Drinks"),
            ("Chocolate Milkshake", 5.99,  "https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=400", "Drinks"),
        ]
        cursor.executemany(
            "INSERT INTO foods (name, price, image, category) VALUES (?, ?, ?, ?)",
            sample_foods
        )

    conn.commit()
    conn.close()


# ─── Cart Helpers ─────────────────────────────────────────────────────────────

def get_cart():
    """Return the current cart from the session (defaults to empty dict)."""
    return session.get("cart", {})


def get_cart_count():
    """Return total number of items (across all quantities) in cart."""
    return sum(item["quantity"] for item in get_cart().values())


def get_cart_total():
    """Return the total price of all items in the cart."""
    return sum(item["price"] * item["quantity"] for item in get_cart().values())


# Make cart count/total available to ALL templates automatically
@app.context_processor
def inject_cart_info():
    return dict(cart_count=get_cart_count(), cart_total=get_cart_total())


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    """Home page: display all food items grouped by category."""
    conn = get_db()
    foods = conn.execute("SELECT * FROM foods ORDER BY category, name").fetchall()
    conn.close()

    # Group foods by category for display
    categories = {}
    for food in foods:
        cat = food["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(food)

    return render_template("home.html", categories=categories)


@app.route("/add_to_cart/<int:food_id>", methods=["POST"])
def add_to_cart(food_id):
    """Add a food item to the session cart (or increment its quantity)."""
    conn = get_db()
    food = conn.execute("SELECT * FROM foods WHERE id = ?", (food_id,)).fetchone()
    conn.close()

    if not food:
        flash("Food item not found.", "danger")
        return redirect(url_for("home"))

    cart = get_cart()
    key = str(food_id)

    if key in cart:
        cart[key]["quantity"] += 1  # Increment quantity if already in cart
    else:
        cart[key] = {
            "id":       food["id"],
            "name":     food["name"],
            "price":    food["price"],
            "image":    food["image"],
            "quantity": 1
        }

    session["cart"] = cart
    flash(f'"{food["name"]}" added to cart!', "success")
    return redirect(url_for("home"))


@app.route("/cart")
def cart():
    """Cart page: display all items in the cart with quantities and total."""
    cart_items = get_cart()
    total = get_cart_total()
    return render_template("cart.html", cart_items=cart_items, total=total)


@app.route("/update_cart/<int:food_id>", methods=["POST"])
def update_cart(food_id):
    """Update the quantity of an item in the cart."""
    cart = get_cart()
    key = str(food_id)
    quantity = int(request.form.get("quantity", 1))

    if key in cart:
        if quantity > 0:
            cart[key]["quantity"] = quantity
        else:
            del cart[key]  # Remove item if quantity set to 0

    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/remove_from_cart/<int:food_id>", methods=["POST"])
def remove_from_cart(food_id):
    """Remove a specific item from the cart."""
    cart = get_cart()
    key = str(food_id)

    if key in cart:
        removed_name = cart[key]["name"]
        del cart[key]
        session["cart"] = cart
        flash(f'"{removed_name}" removed from cart.', "info")

    return redirect(url_for("cart"))


@app.route("/clear_cart", methods=["POST"])
def clear_cart():
    """Clear all items from the cart."""
    session.pop("cart", None)
    flash("Your cart has been cleared.", "info")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    """
    GET:  Show checkout form with order summary.
    POST: Validate form, save order to DB, clear cart, redirect to success.
    """
    cart_items = get_cart()

    if not cart_items:
        flash("Your cart is empty. Add some items first!", "warning")
        return redirect(url_for("home"))

    total = get_cart_total()

    if request.method == "POST":
        name    = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()

        # Basic validation
        if not name or not address:
            flash("Please fill in all required fields.", "danger")
            return render_template("checkout.html", cart_items=cart_items, total=total)

        # Save the order and its items to the database
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO orders (customer_name, address, total) VALUES (?, ?, ?)",
            (name, address, total)
        )
        order_id = cursor.lastrowid  # Get the newly created order's ID

        # Save each cart item as an order_item record
        for item in cart_items.values():
            cursor.execute(
                """INSERT INTO order_items (order_id, food_id, food_name, price, quantity)
                   VALUES (?, ?, ?, ?, ?)""",
                (order_id, item["id"], item["name"], item["price"], item["quantity"])
            )

        conn.commit()
        conn.close()

        session.pop("cart", None)  # Clear cart after successful order

        return redirect(url_for("order_success", order_id=order_id))

    return render_template("checkout.html", cart_items=cart_items, total=total)


@app.route("/order_success/<int:order_id>")
def order_success(order_id):
    """Order success page: show order summary after placement."""
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    items = conn.execute(
        "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
    ).fetchall()
    conn.close()

    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("home"))

    return render_template("order_success.html", order=order, items=items)


# ─── Admin Routes ─────────────────────────────────────────────────────────────

@app.route("/admin", methods=["GET", "POST"])
def admin():
    """
    Admin page to view all food items and add new ones.
    GET:  Show admin panel with food list + add form.
    POST: Process form to insert new food item.
    """
    conn = get_db()

    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        price    = request.form.get("price", "").strip()
        image    = request.form.get("image", "").strip()
        category = request.form.get("category", "Main").strip()

        # Validate inputs
        if not name or not price or not image:
            flash("All fields (name, price, image URL) are required.", "danger")
        else:
            try:
                price = float(price)
                conn.execute(
                    "INSERT INTO foods (name, price, image, category) VALUES (?, ?, ?, ?)",
                    (name, price, image, category)
                )
                conn.commit()
                flash(f'"{name}" has been added to the menu!', "success")
            except ValueError:
                flash("Price must be a valid number.", "danger")

    foods  = conn.execute("SELECT * FROM foods ORDER BY category, name").fetchall()
    orders = conn.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()
    conn.close()

    return render_template("admin.html", foods=foods, orders=orders)


@app.route("/admin/delete_food/<int:food_id>", methods=["POST"])
def delete_food(food_id):
    """Admin: delete a food item from the menu."""
    conn = get_db()
    food = conn.execute("SELECT name FROM foods WHERE id = ?", (food_id,)).fetchone()
    if food:
        conn.execute("DELETE FROM foods WHERE id = ?", (food_id,))
        conn.commit()
        flash(f'"{food["name"]}" has been removed from the menu.', "info")
    conn.close()
    return redirect(url_for("admin"))


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()  # Initialize tables and seed data on first run
    app.run(debug=True)
