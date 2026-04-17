# ============================================================
# GrocerIQ - AI-Based Grocery Intelligence System
# Author  : Neer Marvaniya
# Course  : Python for Data Science (BTCE403T)
# Semester: IV, BTech CE
# ============================================================

# -- Importing required modules --
from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3      # Built-in Python module for database
import datetime     # Built-in module for dates
import os           # Built-in module for file paths

app = Flask(__name__)
app.secret_key = "groceriq2024"   # Needed for sessions and flash messages

DB_PATH = "groceriq.db"


# ============================================================
# DATABASE SETUP
# ============================================================

def get_db():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables and insert demo data on first run."""
    conn = get_db()

    # Users table — stores login info and role
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL,
            role     TEXT    NOT NULL
        )
    """)
    # role = 'user' → household user
    # role = 'manager' → store manager

    # Inventory table — each item belongs to a user
    conn.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER NOT NULL,
            name             TEXT    NOT NULL,
            category         TEXT    NOT NULL,
            current_stock    REAL    NOT NULL,
            unit             TEXT    NOT NULL,
            consumption_rate REAL    NOT NULL
        )
    """)

    # Prices table — managed by store managers
    conn.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            manager_id INTEGER NOT NULL,
            store_name TEXT    NOT NULL,
            item_name  TEXT    NOT NULL,
            price      REAL    NOT NULL,
            UNIQUE(manager_id, item_name)
        )
    """)

    # Usage log table — tracks what each user consumed
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usage_log (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            item_name     TEXT    NOT NULL,
            quantity_used REAL    NOT NULL,
            log_date      TEXT    NOT NULL
        )
    """)

    conn.commit()

    # ── Seed demo data only on first run ──────────────────
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    if count == 0:
        # Demo users
        # Format: (username, password, role)
        demo_users = [
            ("user1",    "pass123",   "user"),
            ("user2",    "pass123",   "user"),
            ("dmart",    "dmart123",  "manager"),
            ("blinkit",  "blink123",  "manager"),
            ("reliance", "reli123",   "manager"),
        ]
        conn.executemany(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            demo_users
        )
        conn.commit()

        # Get user IDs for seeding inventory
        u1 = conn.execute("SELECT id FROM users WHERE username = 'user1'").fetchone()["id"]
        u2 = conn.execute("SELECT id FROM users WHERE username = 'user2'").fetchone()["id"]

        # Inventory for user1
        items_u1 = [
            (u1, "Milk",        "Dairy",      2.5,  "litres", 0.5),
            (u1, "Rice",        "Grains",     3.0,  "kg",     0.2),
            (u1, "Wheat Flour", "Grains",     1.0,  "kg",     0.15),
            (u1, "Cooking Oil", "Oils",       0.8,  "litres", 0.05),
            (u1, "Sugar",       "Pantry",     0.5,  "kg",     0.1),
            (u1, "Dal",         "Lentils",    0.4,  "kg",     0.08),
            (u1, "Tomatoes",    "Vegetables", 0.6,  "kg",     0.3),
        ]
        # Inventory for user2
        items_u2 = [
            (u2, "Milk",        "Dairy",      1.0,  "litres", 0.5),
            (u2, "Onions",      "Vegetables", 1.2,  "kg",     0.2),
            (u2, "Tea Powder",  "Beverages",  0.2,  "kg",     0.03),
            (u2, "Salt",        "Pantry",     0.3,  "kg",     0.02),
            (u2, "Rice",        "Grains",     0.5,  "kg",     0.2),
        ]
        conn.executemany(
            "INSERT INTO inventory (user_id, name, category, current_stock, unit, consumption_rate) VALUES (?,?,?,?,?,?)",
            items_u1 + items_u2
        )

        # Get manager IDs for seeding prices
        dm  = conn.execute("SELECT id FROM users WHERE username = 'dmart'").fetchone()["id"]
        bl  = conn.execute("SELECT id FROM users WHERE username = 'blinkit'").fetchone()["id"]
        re  = conn.execute("SELECT id FROM users WHERE username = 'reliance'").fetchone()["id"]

        # Prices per manager (store)
        prices_dm = [
            (dm, "DMart", "Milk",        52),
            (dm, "DMart", "Rice",        480),
            (dm, "DMart", "Wheat Flour", 45),
            (dm, "DMart", "Cooking Oil", 140),
            (dm, "DMart", "Sugar",       42),
            (dm, "DMart", "Dal",         120),
            (dm, "DMart", "Tomatoes",    30),
            (dm, "DMart", "Onions",      25),
            (dm, "DMart", "Tea Powder",  220),
            (dm, "DMart", "Salt",        18),
        ]
        prices_bl = [
            (bl, "Blinkit", "Milk",        58),
            (bl, "Blinkit", "Rice",        530),
            (bl, "Blinkit", "Wheat Flour", 50),
            (bl, "Blinkit", "Cooking Oil", 155),
            (bl, "Blinkit", "Sugar",       48),
            (bl, "Blinkit", "Dal",         135),
            (bl, "Blinkit", "Tomatoes",    40),
            (bl, "Blinkit", "Onions",      32),
            (bl, "Blinkit", "Tea Powder",  240),
            (bl, "Blinkit", "Salt",        22),
        ]
        prices_re = [
            (re, "Reliance", "Milk",        55),
            (re, "Reliance", "Rice",        500),
            (re, "Reliance", "Wheat Flour", 47),
            (re, "Reliance", "Cooking Oil", 148),
            (re, "Reliance", "Sugar",       44),
            (re, "Reliance", "Dal",         125),
            (re, "Reliance", "Tomatoes",    35),
            (re, "Reliance", "Onions",      28),
            (re, "Reliance", "Tea Powder",  228),
            (re, "Reliance", "Salt",        20),
        ]
        conn.executemany(
            "INSERT INTO prices (manager_id, store_name, item_name, price) VALUES (?,?,?,?)",
            prices_dm + prices_bl + prices_re
        )
        conn.commit()

    conn.close()


# ============================================================
# LOGIN HELPER FUNCTIONS
# ============================================================

def is_logged_in():
    """Check if any user is currently logged in."""
    return "user_id" in session


def is_user():
    """Check if the logged-in person is a household user."""
    return session.get("role") == "user"


def is_manager():
    """Check if the logged-in person is a store manager."""
    return session.get("role") == "manager"


# ============================================================
# AI PREDICTION FUNCTIONS
# ============================================================

def predict_days_left(current_stock, consumption_rate):
    """
    Predict how many days the stock will last.
    Formula: days_left = current_stock / consumption_rate
    """
    if current_stock <= 0:
        return 0
    if consumption_rate <= 0:
        return 999
    days = current_stock / consumption_rate
    return round(days, 1)


def get_status(days_left):
    """Return a status string based on days left."""
    if days_left <= 2:
        return "critical"
    elif days_left <= 5:
        return "warning"
    else:
        return "good"


def get_shopping_list(user_id, db):
    """
    Build a shopping list for a specific user.
    Only includes items with <= 5 days of stock remaining.
    """
    items = db.execute(
        "SELECT * FROM inventory WHERE user_id = ?", (user_id,)
    ).fetchall()

    shopping = []

    for item in items:
        days = predict_days_left(item["current_stock"], item["consumption_rate"])

        if days <= 5:
            amount_needed = (item["consumption_rate"] * 7) - item["current_stock"]
            if amount_needed < 0:
                amount_needed = 0.5
            amount_needed = round(amount_needed, 2)

            if days <= 2:
                priority = "URGENT"
            else:
                priority = "SOON"

            shopping.append({
                "name":          item["name"],
                "category":      item["category"],
                "unit":          item["unit"],
                "days_left":     days,
                "priority":      priority,
                "current_stock": item["current_stock"],
                "suggested_qty": amount_needed,
            })

    shopping = sorted(shopping, key=lambda x: x["days_left"])
    return shopping


def get_cheapest_store(item_name, db):
    """
    Find the cheapest store for a given item across all managers.
    Returns None if no prices exist.
    """
    prices = db.execute(
        "SELECT store_name, price FROM prices WHERE item_name = ? ORDER BY price",
        (item_name,)
    ).fetchall()

    if len(prices) == 0:
        return None

    cheapest_store = prices[0]["store_name"]
    cheapest_price = prices[0]["price"]
    most_expensive = prices[-1]["price"]

    all_prices = []
    for p in prices:
        all_prices.append({
            "store":   p["store_name"],
            "price":   p["price"],
            "is_best": p["store_name"] == cheapest_store
        })

    return {
        "best_store":  cheapest_store,
        "best_price":  cheapest_price,
        "worst_price": most_expensive,
        "all_prices":  all_prices,
    }


# ============================================================
# AUTH ROUTES — Login / Logout / Register
# ============================================================

@app.route("/")
def home():
    """Root page — redirect based on login status and role."""
    if not is_logged_in():
        return redirect(url_for("login"))
    if is_manager():
        return redirect(url_for("manager_dashboard"))
    return redirect(url_for("user_dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    """Login page for both users and managers."""
    if is_logged_in():
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()
        db.close()

        if user:
            # Save user info in session (like a cookie)
            session["user_id"]  = user["id"]
            session["username"] = user["username"]
            session["role"]     = user["role"]

            flash("👋 Welcome back, " + user["username"] + "!", "success")
            return redirect(url_for("home"))
        else:
            flash("❌ Wrong username or password.", "error")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Registration page — only for household users."""
    if is_logged_in():
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        confirm  = request.form["confirm"]

        if password != confirm:
            flash("❌ Passwords do not match.", "error")
            return render_template("register.html")

        db = get_db()
        existing = db.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()

        if existing:
            flash("❌ Username already taken. Choose another.", "error")
            db.close()
            return render_template("register.html")

        # New registrations are always 'user' role (not manager)
        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, 'user')",
            (username, password)
        )
        db.commit()
        db.close()

        flash("✅ Account created! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    """Clear the session and log out."""
    session.clear()
    flash("👋 You have been logged out.", "info")
    return redirect(url_for("login"))


# ============================================================
# USER ROUTES — Household User
# ============================================================

@app.route("/user/dashboard")
def user_dashboard():
    """User's home page — shows their inventory with AI predictions."""
    if not is_logged_in() or not is_user():
        flash("Please log in as a user.", "warning")
        return redirect(url_for("login"))

    user_id = session["user_id"]
    db = get_db()

    items = db.execute(
        "SELECT * FROM inventory WHERE user_id = ? ORDER BY name",
        (user_id,)
    ).fetchall()

    inventory = []
    for item in items:
        days   = predict_days_left(item["current_stock"], item["consumption_rate"])
        status = get_status(days)
        inventory.append({
            "id":               item["id"],
            "name":             item["name"],
            "category":         item["category"],
            "current_stock":    item["current_stock"],
            "unit":             item["unit"],
            "consumption_rate": item["consumption_rate"],
            "days_left":        days,
            "status":           status,
        })

    shopping_list  = get_shopping_list(user_id, db)
    total_items    = len(items)
    critical_count = 0
    for item in inventory:
        if item["status"] == "critical":
            critical_count = critical_count + 1

    db.close()
    return render_template(
        "user_dashboard.html",
        inventory=inventory,
        shopping_list=shopping_list,
        total_items=total_items,
        critical_count=critical_count,
    )


@app.route("/user/add_item", methods=["POST"])
def user_add_item():
    """Add a new item to the logged-in user's inventory."""
    if not is_logged_in() or not is_user():
        return redirect(url_for("login"))

    user_id          = session["user_id"]
    name             = request.form["name"].strip().title()
    category         = request.form["category"]
    current_stock    = float(request.form["current_stock"])
    unit             = request.form["unit"]
    consumption_rate = float(request.form["consumption_rate"])

    db = get_db()
    existing = db.execute(
        "SELECT id FROM inventory WHERE user_id = ? AND name = ?",
        (user_id, name)
    ).fetchone()

    if existing:
        flash("'" + name + "' already exists. Use Update Stock.", "warning")
    else:
        db.execute(
            "INSERT INTO inventory (user_id, name, category, current_stock, unit, consumption_rate) VALUES (?,?,?,?,?,?)",
            (user_id, name, category, current_stock, unit, consumption_rate)
        )
        db.commit()
        flash("✅ " + name + " added!", "success")

    db.close()
    return redirect(url_for("user_dashboard"))


@app.route("/user/update_stock/<int:item_id>", methods=["POST"])
def user_update_stock(item_id):
    """Update stock quantity of an item."""
    if not is_logged_in() or not is_user():
        return redirect(url_for("login"))

    new_stock = float(request.form["new_stock"])
    db = get_db()
    # Make sure the item belongs to this user before updating
    db.execute(
        "UPDATE inventory SET current_stock = ? WHERE id = ? AND user_id = ?",
        (new_stock, item_id, session["user_id"])
    )
    db.commit()
    db.close()
    flash("✅ Stock updated!", "success")
    return redirect(url_for("user_dashboard"))


@app.route("/user/log_usage/<int:item_id>", methods=["POST"])
def user_log_usage(item_id):
    """Log daily usage and update the AI consumption rate."""
    if not is_logged_in() or not is_user():
        return redirect(url_for("login"))

    used    = float(request.form["used"])
    user_id = session["user_id"]
    db      = get_db()

    item = db.execute(
        "SELECT * FROM inventory WHERE id = ? AND user_id = ?",
        (item_id, user_id)
    ).fetchone()

    if item is None:
        flash("Item not found.", "error")
        db.close()
        return redirect(url_for("user_dashboard"))

    new_stock = item["current_stock"] - used
    if new_stock < 0:
        new_stock = 0

    today = str(datetime.date.today())
    db.execute(
        "INSERT INTO usage_log (user_id, item_name, quantity_used, log_date) VALUES (?,?,?,?)",
        (user_id, item["name"], used, today)
    )

    # Recalculate consumption rate from last 7 logs (AI learning)
    recent_logs = db.execute(
        "SELECT quantity_used FROM usage_log WHERE user_id = ? AND item_name = ? ORDER BY log_date DESC LIMIT 7",
        (user_id, item["name"])
    ).fetchall()

    if len(recent_logs) > 0:
        total_used = 0
        for log in recent_logs:
            total_used = total_used + log["quantity_used"]
        new_rate = round(total_used / len(recent_logs), 3)
    else:
        new_rate = item["consumption_rate"]

    db.execute(
        "UPDATE inventory SET current_stock = ?, consumption_rate = ? WHERE id = ? AND user_id = ?",
        (new_stock, new_rate, item_id, user_id)
    )
    db.commit()
    db.close()
    flash("📊 Usage logged! Rate updated.", "success")
    return redirect(url_for("user_dashboard"))


@app.route("/user/delete_item/<int:item_id>", methods=["POST"])
def user_delete_item(item_id):
    """Delete an item from the user's inventory."""
    if not is_logged_in() or not is_user():
        return redirect(url_for("login"))

    db = get_db()
    db.execute(
        "DELETE FROM inventory WHERE id = ? AND user_id = ?",
        (item_id, session["user_id"])
    )
    db.commit()
    db.close()
    flash("🗑️ Item deleted.", "info")
    return redirect(url_for("user_dashboard"))


@app.route("/user/shopping")
def user_shopping():
    """User's smart shopping page with price comparison."""
    if not is_logged_in() or not is_user():
        return redirect(url_for("login"))

    user_id = session["user_id"]
    db = get_db()
    shopping_list = get_shopping_list(user_id, db)

    plan = []
    for item in shopping_list:
        store_info = get_cheapest_store(item["name"], db)

        plan_item = {
            "name":          item["name"],
            "category":      item["category"],
            "unit":          item["unit"],
            "days_left":     item["days_left"],
            "priority":      item["priority"],
            "suggested_qty": item["suggested_qty"],
        }

        if store_info is not None:
            plan_item["best_store"] = store_info["best_store"]
            plan_item["best_price"] = store_info["best_price"]
            plan_item["savings"]    = round(
                (store_info["worst_price"] - store_info["best_price"]) * item["suggested_qty"], 2
            )
            plan_item["all_prices"] = store_info["all_prices"]
        else:
            plan_item["best_store"] = None
            plan_item["best_price"] = None
            plan_item["savings"]    = 0
            plan_item["all_prices"] = []

        plan.append(plan_item)

    db.close()
    return render_template("user_shopping.html", plan=plan)


# ============================================================
# MANAGER ROUTES — Store Manager
# ============================================================

@app.route("/manager/dashboard")
def manager_dashboard():
    """
    Manager's home page.
    Shows: their store's prices + all users' shopping activity.
    """
    if not is_logged_in() or not is_manager():
        flash("Please log in as a store manager.", "warning")
        return redirect(url_for("login"))

    manager_id = session["user_id"]
    db = get_db()

    # Get manager's store name (from their prices)
    store_row = db.execute(
        "SELECT store_name FROM prices WHERE manager_id = ? LIMIT 1",
        (manager_id,)
    ).fetchone()
    store_name = store_row["store_name"] if store_row else session["username"].title()

    # Get this manager's prices
    my_prices = db.execute(
        "SELECT * FROM prices WHERE manager_id = ? ORDER BY item_name",
        (manager_id,)
    ).fetchall()

    # ── Customer Activity ──────────────────────────────────
    # Collect all items that users need to buy (shopping lists)
    # This tells the manager what customers are looking to purchase

    all_users = db.execute("SELECT * FROM users WHERE role = 'user'").fetchall()

    customer_activity = []
    for user in all_users:
        shopping = get_shopping_list(user["id"], db)
        if len(shopping) > 0:
            # For each item, check if this manager's store has the best price
            for item in shopping:
                store_info = get_cheapest_store(item["name"], db)
                is_cheapest = False
                my_price    = None

                # Check if this manager has a price for this item
                my_price_row = db.execute(
                    "SELECT price FROM prices WHERE manager_id = ? AND item_name = ?",
                    (manager_id, item["name"])
                ).fetchone()

                if my_price_row:
                    my_price = my_price_row["price"]
                    if store_info and store_info["best_store"] == store_name:
                        is_cheapest = True

                customer_activity.append({
                    "username":    user["username"],
                    "item_name":   item["name"],
                    "suggested_qty": item["suggested_qty"],
                    "unit":        item["unit"],
                    "priority":    item["priority"],
                    "my_price":    my_price,
                    "is_cheapest": is_cheapest,
                })

    db.close()
    return render_template(
        "manager_dashboard.html",
        store_name=store_name,
        my_prices=my_prices,
        customer_activity=customer_activity,
    )


@app.route("/manager/update_price/<int:price_id>", methods=["POST"])
def manager_update_price(price_id):
    """Update the price of an item."""
    if not is_logged_in() or not is_manager():
        return redirect(url_for("login"))

    new_price = float(request.form["new_price"])
    db = get_db()
    # Only update if this price belongs to this manager
    db.execute(
        "UPDATE prices SET price = ? WHERE id = ? AND manager_id = ?",
        (new_price, price_id, session["user_id"])
    )
    db.commit()
    db.close()
    flash("✅ Price updated!", "success")
    return redirect(url_for("manager_dashboard"))


@app.route("/manager/add_price", methods=["POST"])
def manager_add_price():
    """Add a new item price for this manager's store."""
    if not is_logged_in() or not is_manager():
        return redirect(url_for("login"))

    manager_id = session["user_id"]
    item_name  = request.form["item_name"].strip().title()
    price      = float(request.form["price"])

    db = get_db()

    # Get store name from existing prices, or use username
    store_row  = db.execute(
        "SELECT store_name FROM prices WHERE manager_id = ? LIMIT 1",
        (manager_id,)
    ).fetchone()
    store_name = store_row["store_name"] if store_row else session["username"].title()

    existing = db.execute(
        "SELECT id FROM prices WHERE manager_id = ? AND item_name = ?",
        (manager_id, item_name)
    ).fetchone()

    if existing:
        db.execute(
            "UPDATE prices SET price = ? WHERE manager_id = ? AND item_name = ?",
            (price, manager_id, item_name)
        )
        flash("✅ Price updated for " + item_name, "success")
    else:
        db.execute(
            "INSERT INTO prices (manager_id, store_name, item_name, price) VALUES (?,?,?,?)",
            (manager_id, store_name, item_name, price)
        )
        flash("✅ Price added for " + item_name, "success")

    db.commit()
    db.close()
    return redirect(url_for("manager_dashboard"))


@app.route("/manager/delete_price/<int:price_id>", methods=["POST"])
def manager_delete_price(price_id):
    """Remove an item price."""
    if not is_logged_in() or not is_manager():
        return redirect(url_for("login"))

    db = get_db()
    db.execute(
        "DELETE FROM prices WHERE id = ? AND manager_id = ?",
        (price_id, session["user_id"])
    )
    db.commit()
    db.close()
    flash("🗑️ Price removed.", "info")
    return redirect(url_for("manager_dashboard"))


# ============================================================
# START THE APP
# ============================================================

init_db()

if __name__ == "__main__":
    app.run(debug=True)
