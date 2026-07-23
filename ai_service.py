"""
AI Integration Service for AI Pantry Management System
Uses Google Gemini AI to generate zero-waste recipes and smart shopping lists.
Includes intelligent fallback offline engines when API key is not available.
"""

import os
import json
import requests

def get_gemini_api_key(provided_key=None):
    if provided_key and len(provided_key.strip()) > 5:
        return provided_key.strip()
    return os.environ.get("GEMINI_API_KEY", "").strip()

def generate_recipes_with_gemini(items, api_key):
    """
    Calls Google Gemini REST API / SDK to generate recipes based on expiring pantry items.
    """
    items_text = ", ".join([f"{item['name']} ({item['quantity']} {item['unit']}, Status: {item['status']}, Expiring: {item['expiry_date']})" for item in items])
    
    prompt = f"""You are a master culinary chef and zero-waste food expert.
Here are the ingredients currently available in the user's pantry, with priority given to items expiring soon:
{items_text}

Generate 3 delicious, creative recipes that prioritize using the expiring ingredients to prevent food waste.
Return ONLY a valid JSON array containing objects with the following schema:
[
  {{
    "title": "Recipe Title",
    "prep_time": "15 mins",
    "cook_time": "20 mins",
    "difficulty": "Easy",
    "waste_reduction_tip": "Reduces waste by using up your expiring strawberries & milk!",
    "ingredients_used": ["Strawberries", "Milk", "Sugar"],
    "missing_ingredients": ["Vanilla extract"],
    "instructions": [
      "Step 1...",
      "Step 2..."
    ]
  }}
]
Do NOT return markdown formatting backticks outside the JSON array. Output raw JSON only.
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    response = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=15)
    if response.status_code == 200:
        data = response.json()
        raw_text = data['candidates'][0]['content']['parts'][0]['text']
        # Clean potential markdown codeblock formatting
        if "```json" in raw_text:
            raw_text = raw_text.split("```json")[1].split("```")[0]
        elif "```" in raw_text:
            raw_text = raw_text.split("```")[1].split("```")[0]
        return json.loads(raw_text.strip())
    else:
        raise Exception(f"Gemini API Error ({response.status_code}): {response.text}")

def fallback_recipes(items):
    """
    Intelligent offline fallback recipe generator.
    """
    item_names = [i["name"].lower() for i in items]
    recipes = []
    
    # Generic fallback 1: Stir Fry / Bowl
    recipes.append({
        "title": "Zero-Waste Pantry Stir-Fry Delight",
        "prep_time": "10 mins",
        "cook_time": "15 mins",
        "difficulty": "Easy",
        "waste_reduction_tip": f"Saves {', '.join([i['name'] for i in items[:3]])} before they spoil!",
        "ingredients_used": [i["name"] for i in items[:4]],
        "missing_ingredients": ["Soy sauce", "Cooking oil", "Garlic"],
        "instructions": [
            "Heat 1 tbsp cooking oil in a large skillet or wok over medium-high heat.",
            "Dice vegetables and proteins into even bite-sized pieces.",
            "Sauté garlic and harder vegetables first for 3-4 minutes until softened.",
            "Add remaining expiring ingredients and toss with soy sauce or seasoning of choice.",
            "Serve hot over rice, noodles, or enjoy as a healthy protein bowl!"
        ]
    })
    
    # Generic fallback 2: Soup / Stew
    recipes.append({
        "title": "Hearty Pantry Rescue Vegetable & Grain Soup",
        "prep_time": "15 mins",
        "cook_time": "25 mins",
        "difficulty": "Medium",
        "waste_reduction_tip": "Simmers over-ripe produce into a nutrient-rich savory broth.",
        "ingredients_used": [i["name"] for i in items[1:5]] if len(items) > 1 else [items[0]["name"]],
        "missing_ingredients": ["Vegetable broth", "Salt & Black Pepper", "Herbs"],
        "instructions": [
            "Chop your expiring vegetables and aromatics finely.",
            "In a soup pot, heat olive oil and sauté aromatics until fragrant.",
            "Pour in 4 cups of vegetable or chicken broth and bring to a gentle boil.",
            "Simmer for 20 minutes until ingredients are tender.",
            "Season to taste with salt, pepper, and fresh herbs before serving warmly."
        ]
    })

    # Generic fallback 3: Frittata / Bake
    recipes.append({
        "title": "Golden Pantry Omelette Frittata",
        "prep_time": "8 mins",
        "cook_time": "12 mins",
        "difficulty": "Easy",
        "waste_reduction_tip": "Perfect for incorporating expiring dairy, cheese, herbs, and meats into breakfast or dinner.",
        "ingredients_used": [i["name"] for i in items if "milk" in i["name"].lower() or "cheese" in i["name"].lower() or "egg" in i["name"].lower() or "vegetable" in i["category"].lower() or "meat" in i["category"].lower()][:3] or [items[0]["name"]],
        "missing_ingredients": ["3 Eggs", "Butter", "Pinch of salt"],
        "instructions": [
            "Whisk 3 eggs in a bowl with a splash of milk, salt, and pepper.",
            "Lightly sauté your chopped pantry items in a skillet with butter.",
            "Pour whisked egg mixture over the cooked ingredients.",
            "Cook undisturbed over low heat until edges set, top with cheese, and serve!"
        ]
    })
    return recipes

def generate_recipes(items, api_key=None):
    if not items:
        return []
    key = get_gemini_api_key(api_key)
    if key:
        try:
            return generate_recipes_with_gemini(items, key)
        except Exception as e:
            print(f"Gemini API recipe error, using smart fallback: {e}")
    return fallback_recipes(items)


def generate_shopping_list_with_gemini(items, api_key):
    """
    Calls Google Gemini REST API / SDK to generate a smart shopping list.
    """
    items_text = ", ".join([f"{item['name']} ({item['quantity']} {item['unit']}, Status: {item['status']})" for item in items])
    
    prompt = f"""You are a smart home pantry assistant. Here is the current pantry inventory:
{items_text}

Analyze the items (especially items that are EXPIRED, LOW in quantity, or missing essential staples like milk, bread, eggs, oil, spices, fresh produce).
Generate a structured smart shopping list categorized by supermarket aisle.

Return ONLY a valid JSON object with the following structure:
{{
  "recommendation_summary": "Your pantry is low on fresh greens and dairy essentials. Here is your targeted shopping list to replenish without overbuying.",
  "categories": [
    {{
      "aisle": "Produce & Fresh Fruits",
      "items": [
        {{"name": "Organic Spinach", "reason": "Low produce stock & replace expired lettuce", "suggested_qty": "1 bag"}},
        {{"name": "Avocados", "reason": "Replenish expiring avocado supply", "suggested_qty": "3 pcs"}}
      ]
    }},
    {{
      "aisle": "Dairy & Cold Goods",
      "items": [
        {{"name": "Whole Milk", "reason": "Replace expired whole milk", "suggested_qty": "1 gallon"}}
      ]
    }}
  ]
}}
Do NOT return markdown formatting backticks outside the JSON object. Output raw JSON only.
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    response = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=15)
    if response.status_code == 200:
        data = response.json()
        raw_text = data['candidates'][0]['content']['parts'][0]['text']
        if "```json" in raw_text:
            raw_text = raw_text.split("```json")[1].split("```")[0]
        elif "```" in raw_text:
            raw_text = raw_text.split("```")[1].split("```")[0]
        return json.loads(raw_text.strip())
    else:
        raise Exception(f"Gemini API Error ({response.status_code}): {response.text}")

def fallback_shopping_list(items):
    """
    Offline fallback shopping list generator based on pantry analysis.
    """
    expired_items = [i for i in items if i["status"] == "Expired"]
    expiring_items = [i for i in items if i["status"] == "Expiring Soon"]
    
    shopping_categories = []
    
    # Replacement items for expired
    produce_replacements = []
    dairy_replacements = []
    pantry_replacements = []
    
    for i in expired_items + expiring_items:
        cat = i["category"]
        suggestion = {"name": i["name"], "reason": f"Replenish {i['status'].lower()} item", "suggested_qty": f"1 {i['unit']}"}
        if "Produce" in cat or "Fruit" in cat or "Vegetable" in cat:
            produce_replacements.append(suggestion)
        elif "Dairy" in cat or "Egg" in cat:
            dairy_replacements.append(suggestion)
        else:
            pantry_replacements.append(suggestion)
            
    # Add default pantry staples if missing
    names_str = " ".join([i["name"].lower() for i in items])
    if "milk" not in names_str:
        dairy_replacements.append({"name": "Fresh Milk", "reason": "Essential dairy staple", "suggested_qty": "1 Gallon"})
    if "egg" not in names_str:
        dairy_replacements.append({"name": "Eggs (Large)", "reason": "Pantry staple protein", "suggested_qty": "1 Dozen"})
    if "bread" not in names_str:
        pantry_replacements.append({"name": "Whole Wheat Bread", "reason": "Bakery staple", "suggested_qty": "1 Loaf"})
    if "spinach" not in names_str and "lettuce" not in names_str:
        produce_replacements.append({"name": "Fresh Spinach / Greens", "reason": "Fresh vitamin boost", "suggested_qty": "1 Pack"})
        
    if produce_replacements:
        shopping_categories.append({"aisle": "🥦 Produce & Fresh Produce", "items": produce_replacements})
    if dairy_replacements:
        shopping_categories.append({"aisle": "🥛 Dairy, Cheese & Eggs", "items": dairy_replacements})
    if pantry_replacements:
        shopping_categories.append({"aisle": "🥫 Bakery & Dry Goods", "items": pantry_replacements})
        
    if not shopping_categories:
        shopping_categories.append({
            "aisle": "🛒 General Pantry Restock",
            "items": [
                {"name": "Olive Oil", "reason": "Pantry cooking essential", "suggested_qty": "1 Bottle"},
                {"name": "Garlic & Onions", "reason": "Flavor base staples", "suggested_qty": "1 Bag"}
            ]
        })

    return {
        "recommendation_summary": f"Based on your current pantry scan ({len(expired_items)} expired items, {len(expiring_items)} expiring soon), here is your suggested restock list:",
        "categories": shopping_categories
    }

def generate_shopping_list(items, api_key=None):
    key = get_gemini_api_key(api_key)
    if key:
        try:
            return generate_shopping_list_with_gemini(items, key)
        except Exception as e:
            print(f"Gemini API shopping list error, using smart fallback: {e}")
    return fallback_shopping_list(items)
