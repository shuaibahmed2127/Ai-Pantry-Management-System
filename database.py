"""
Database Access Layer for AI Pantry Management System
Uses SQLite3 for permanent local storage.
"""

import sqlite3
import os
from datetime import datetime, date, timedelta
from food_emoji import get_food_emoji

DB_PATH = os.path.join(os.path.dirname(__file__), "pantry.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def compute_status_and_days(expiry_date_str):
    """
    Computes status (Fresh, Expiring Soon, Expired) and days left based on today's date.
    Expiring soon = expires within 3 days (inclusive of today).
    """
    try:
        exp_date = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return "Fresh", 999, "🟢", "Fresh"

    today = date.today()
    delta_days = (exp_date - today).days

    if delta_days < 0:
        days_label = f"Expired {abs(delta_days)} day{'s' if abs(delta_days) != 1 else ''} ago"
        return "Expired", delta_days, "🔴", days_label
    elif delta_days <= 3:
        if delta_days == 0:
            days_label = "Expires today!"
        elif delta_days == 1:
            days_label = "Expires tomorrow!"
        else:
            days_label = f"Expires in {delta_days} days"
        return "Expiring Soon", delta_days, "🟡", days_label
    else:
        days_label = f"Fresh for {delta_days} days"
        return "Fresh", delta_days, "🟢", days_label

def init_db():
    """
    Creates tables if not exists and inserts initial seed data if DB is new.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pantry_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity REAL NOT NULL DEFAULT 1,
        unit TEXT NOT NULL DEFAULT 'pcs',
        purchase_date TEXT NOT NULL,
        expiry_date TEXT NOT NULL,
        storage_location TEXT NOT NULL DEFAULT 'Pantry',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()

    # Check if empty, add sample items if empty
    cursor.execute("SELECT COUNT(*) FROM pantry_items")
    count = cursor.fetchone()[0]
    
    if count == 0:
        today = date.today()
        sample_items = [
            ("Whole Milk", "Dairy & Eggs", 2, "liters", (today - timedelta(days=5)).strftime("%Y-%m-%d"), (today + timedelta(days=1)).strftime("%Y-%m-%d"), "Fridge", "Organic 2% Milk"),
            ("Avocados", "Produce", 4, "pcs", (today - timedelta(days=2)).strftime("%Y-%m-%d"), (today + timedelta(days=2)).strftime("%Y-%m-%d"), "Countertop", "Ripe for guacamole"),
            ("Greek Yogurt", "Dairy & Eggs", 1, "pack", (today - timedelta(days=10)).strftime("%Y-%m-%d"), (today - timedelta(days=1)).strftime("%Y-%m-%d"), "Fridge", "Plain unsweetened"),
            ("Fresh Strawberries", "Produce", 1, "box", (today - timedelta(days=3)).strftime("%Y-%m-%d"), (today + timedelta(days=1)).strftime("%Y-%m-%d"), "Fridge", "Sweet strawberries"),
            ("Sourdough Bread", "Bakery", 1, "loaf", (today - timedelta(days=4)).strftime("%Y-%m-%d"), (today + timedelta(days=7)).strftime("%Y-%m-%d"), "Pantry", "Artisanal bakery bread"),
            ("Chicken Breast", "Meat & Poultry", 1.5, "kg", (today - timedelta(days=1)).strftime("%Y-%m-%d"), (today + timedelta(days=12)).strftime("%Y-%m-%d"), "Freezer", "Free-range chicken"),
            ("Cheddar Cheese", "Dairy & Eggs", 300, "g", (today - timedelta(days=8)).strftime("%Y-%m-%d"), (today + timedelta(days=15)).strftime("%Y-%m-%d"), "Fridge", "Sharp cheddar block"),
            ("Canned Tomatoes", "Pantry", 3, "cans", (today - timedelta(days=30)).strftime("%Y-%m-%d"), (today + timedelta(days=180)).strftime("%Y-%m-%d"), "Cabinet", "Peeled Plum Tomatoes"),
            ("Bananas", "Produce", 6, "pcs", (today - timedelta(days=6)).strftime("%Y-%m-%d"), (today - timedelta(days=2)).strftime("%Y-%m-%d"), "Countertop", "Overripe bananas"),
            ("Olive Oil", "Condiments & Spices", 1, "bottle", (today - timedelta(days=60)).strftime("%Y-%m-%d"), (today + timedelta(days=300)).strftime("%Y-%m-%d"), "Pantry", "Extra virgin olive oil")
        ]
        
        cursor.executemany("""
        INSERT INTO pantry_items (name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_items)
        conn.commit()
        
    conn.close()

def format_item_row(row):
    """
    Turns SQLite row dict into full object with status, emoji, days left.
    """
    item = dict(row)
    status, days_left, status_indicator, days_label = compute_status_and_days(item["expiry_date"])
    emoji = get_food_emoji(item["name"], item["category"])
    
    item["status"] = status
    item["days_left"] = days_left
    item["status_indicator"] = status_indicator
    item["days_label"] = days_label
    item["emoji"] = emoji
    return item

def get_all_items(search="", category="", location="", status=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM pantry_items WHERE 1=1"
    params = []
    
    if search:
        query += " AND (name LIKE ? OR notes LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    if category and category != "All":
        query += " AND category = ?"
        params.append(category)
    if location and location != "All":
        query += " AND storage_location = ?"
        params.append(location)
        
    query += " ORDER BY expiry_date ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    items = [format_item_row(r) for r in rows]
    
    # Filter by status if specified
    if status and status != "All":
        items = [i for i in items if i["status"] == status]
        
    return items

def get_item_by_id(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pantry_items WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return format_item_row(row)
    return None

def add_item(name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO pantry_items (name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return get_item_by_id(new_id)

def update_item(item_id, name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE pantry_items
    SET name = ?, category = ?, quantity = ?, unit = ?, purchase_date = ?, expiry_date = ?, storage_location = ?, notes = ?
    WHERE id = ?
    """, (name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes, item_id))
    conn.commit()
    conn.close()
    return get_item_by_id(item_id)

def delete_item(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pantry_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return True

def get_dashboard_stats():
    items = get_all_items()
    total_items = len(items)
    
    fresh_count = sum(1 for i in items if i["status"] == "Fresh")
    expiring_soon_count = sum(1 for i in items if i["status"] == "Expiring Soon")
    expired_count = sum(1 for i in items if i["status"] == "Expired")
    
    # Pantry Health Score Calculation:
    # Health = (Fresh + 0.5 * Expiring Soon) / Total * 100
    if total_items > 0:
        health_score = round(((fresh_count + 0.5 * expiring_soon_count) / total_items) * 100, 1)
    else:
        health_score = 100.0

    # Category Breakdown
    cat_counts = {}
    for i in items:
        cat = i["category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
        
    # Location Breakdown
    loc_counts = {}
    for i in items:
        loc = i["storage_location"]
        loc_counts[loc] = loc_counts.get(loc, 0) + 1

    # Urgent Notifications
    notifications = []
    for i in items:
        if i["status"] == "Expired":
            notifications.append({
                "type": "error",
                "title": f"Expired: {i['emoji']} {i['name']}",
                "message": f"Expired {i['days_label'].replace('Expired ', '')}. Consider removing from {i['storage_location']}.",
                "item_id": i["id"]
            })
        elif i["status"] == "Expiring Soon":
            notifications.append({
                "type": "warning",
                "title": f"Expiring Soon: {i['emoji']} {i['name']}",
                "message": f"{i['days_label']} ({i['quantity']} {i['unit']} in {i['storage_location']}). Use soon in AI Recipe Generator!",
                "item_id": i["id"]
            })

    return {
        "total_items": total_items,
        "fresh_count": fresh_count,
        "expiring_soon_count": expiring_soon_count,
        "expired_count": expired_count,
        "health_score": health_score,
        "category_counts": cat_counts,
        "location_counts": loc_counts,
        "notifications": notifications,
        "expiring_items": [i for i in items if i["status"] in ["Expiring Soon", "Expired"]],
        "recent_items": sorted(items, key=lambda x: x["created_at"] if "created_at" in x else "", reverse=True)[:5]
    }
