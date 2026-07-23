"""
Flask Server for AI Pantry Management System
Serves RESTful APIs and UI frontend template.
"""

from flask import Flask, render_template, jsonify, request
import database
import ai_service

app = Flask(__name__)

# Initialize database schema & seed data
database.init_db()

@app.route("/")
def index():
    return render_template("index.html")

# ==================== ITEM CRUD APIs ====================

@app.route("/api/items", methods=["GET"])
def get_items():
    search = request.args.get("search", "")
    category = request.args.get("category", "")
    location = request.args.get("location", "")
    status = request.args.get("status", "")
    
    items = database.get_all_items(search, category, location, status)
    return jsonify({"success": True, "items": items, "count": len(items)})

@app.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = database.get_item_by_id(item_id)
    if not item:
        return jsonify({"success": False, "error": "Item not found"}), 404
    return jsonify({"success": True, "item": item})

@app.route("/api/items", methods=["POST"])
def add_item():
    data = request.json or {}
    
    name = data.get("name", "").strip()
    category = data.get("category", "").strip()
    quantity = data.get("quantity")
    unit = data.get("unit", "pcs").strip()
    purchase_date = data.get("purchase_date", "").strip()
    expiry_date = data.get("expiry_date", "").strip()
    storage_location = data.get("storage_location", "Pantry").strip()
    notes = data.get("notes", "").strip()
    
    # Input validation
    if not name:
        return jsonify({"success": False, "error": "Food Name is required"}), 400
    if not category:
        return jsonify({"success": False, "error": "Category is required"}), 400
    try:
        quantity = float(quantity)
        if quantity <= 0:
            return jsonify({"success": False, "error": "Quantity must be greater than 0"}), 400
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid quantity number"}), 400
        
    if not purchase_date or not expiry_date:
        return jsonify({"success": False, "error": "Purchase date and Expiry date are required"}), 400
        
    new_item = database.add_item(name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes)
    return jsonify({"success": True, "item": new_item, "message": "Food item added successfully!"}), 201

@app.route("/api/items/<int:item_id>", methods=["PUT"])
def update_item(item_id):
    existing = database.get_item_by_id(item_id)
    if not existing:
        return jsonify({"success": False, "error": "Item not found"}), 404
        
    data = request.json or {}
    name = data.get("name", existing["name"]).strip()
    category = data.get("category", existing["category"]).strip()
    quantity = data.get("quantity", existing["quantity"])
    unit = data.get("unit", existing["unit"]).strip()
    purchase_date = data.get("purchase_date", existing["purchase_date"]).strip()
    expiry_date = data.get("expiry_date", existing["expiry_date"]).strip()
    storage_location = data.get("storage_location", existing["storage_location"]).strip()
    notes = data.get("notes", existing["notes"]).strip()
    
    if not name or not category or not purchase_date or not expiry_date:
        return jsonify({"success": False, "error": "All required fields must be provided"}), 400
    try:
        quantity = float(quantity)
        if quantity <= 0:
            return jsonify({"success": False, "error": "Quantity must be greater than 0"}), 400
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid quantity number"}), 400

    updated_item = database.update_item(item_id, name, category, quantity, unit, purchase_date, expiry_date, storage_location, notes)
    return jsonify({"success": True, "item": updated_item, "message": "Item updated successfully!"})

@app.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    existing = database.get_item_by_id(item_id)
    if not existing:
        return jsonify({"success": False, "error": "Item not found"}), 404
    database.delete_item(item_id)
    return jsonify({"success": True, "message": "Item deleted from pantry database!"})

# ==================== DASHBOARD & STATS APIs ====================

@app.route("/api/dashboard/stats", methods=["GET"])
def get_stats():
    stats = database.get_dashboard_stats()
    return jsonify({"success": True, "stats": stats})

# ==================== AI GENERATOR APIs ====================

@app.route("/api/ai/recipes", methods=["POST"])
def generate_ai_recipes():
    data = request.json or {}
    api_key = data.get("api_key", None)
    item_ids = data.get("item_ids", [])
    
    all_items = database.get_all_items()
    if item_ids:
        target_items = [i for i in all_items if i["id"] in item_ids]
    else:
        # Prioritize expiring soon or expired items, or all items
        target_items = [i for i in all_items if i["status"] in ["Expiring Soon", "Expired"]]
        if not target_items:
            target_items = all_items
            
    if not target_items:
        return jsonify({"success": False, "error": "No food items found in your pantry to generate recipes."}), 400
        
    recipes = ai_service.generate_recipes(target_items, api_key)
    return jsonify({"success": True, "recipes": recipes, "items_used_count": len(target_items)})

@app.route("/api/ai/shopping-list", methods=["POST"])
def generate_ai_shopping_list():
    data = request.json or {}
    api_key = data.get("api_key", None)
    
    all_items = database.get_all_items()
    shopping_data = ai_service.generate_shopping_list(all_items, api_key)
    return jsonify({"success": True, "shopping_list": shopping_data})

if __name__ == "__main__":
    print("Starting AI Pantry Management System at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)

