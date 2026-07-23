"""
Food Emoji Lookup Module for AI Pantry Management System
Provides mapping from item names and categories to accurate food emojis.
"""

# Specific keyword to emoji mapping
FOOD_EMOJI_MAP = {
    # Fruits
    "apple": "🍎", "green apple": "🍏", "pear": "🍐", "peach": "🍑", "cherries": "🍒", "cherry": "🍒",
    "strawberry": "🍓", "strawberries": "🍓", "blueberry": "🫐", "blueberries": "🫐", "kiwi": "🥝",
    "tomato": "🍅", "coconut": "🥥", "avocado": "🥑", "eggplant": "🍆", "potato": "🥔", "potatoes": "🥔",
    "carrot": "🥕", "corn": "🌽", "hot pepper": "🌶️", "chili": "🌶️", "pepper": "🫑", "bell pepper": "🫑",
    "cucumber": "🥒", "leafy green": "🥬", "lettuce": "🥬", "spinach": "🥬", "broccoli": "🥦",
    "garlic": "🧄", "onion": "🧅", "mushroom": "🍄", "peanuts": "🥜", "peanut": "🥜", "chestnut": "🌰",
    "banana": "🍌", "lemon": "🍋", "orange": "🍊", "tangerine": "🍊", "watermelon": "🍉", "grape": "🍇",
    "grapes": "🍇", "melon": "🍈", "pineapple": "🍍", "mango": "🥭", "red apple": "🍎",

    # Dairy & Eggs
    "milk": "🥛", "cheese": "🧀", "butter": "🧈", "egg": "🥚", "eggs": "🥚", "yogurt": "🍦",
    "cream": "🥛", "ice cream": "🍨", "cottage cheese": "🧀", "sour cream": "🥛",

    # Bakery & Grains
    "bread": "🍞", "croissant": "🥐", "baguette": "🥖", "flatbread": "🫓", "pretzel": "🥨",
    "bagel": "🥯", "pancake": "🥞", "waffle": "🧇", "rice": "🍚", "cooked rice": "🍚",
    "spaghetti": "🍝", "pasta": "🍝", "noodle": "🍜", "noodles": "🍜", "ramen": "🍜",
    "cereal": "🥣", "oats": "🥣", "oatmeal": "🥣", "flour": "🌾", "wheat": "🌾",

    # Meat, Poultry & Seafood
    "chicken": "🍗", "chicken breast": "🍗", "turkey": "🦃", "duck": "🦆", "beef": "🥩",
    "steak": "🥩", "pork": "🥓", "bacon": "🥓", "sausage": "🌭", "hot dog": "🌭",
    "meatball": "🧆", "fish": "🐟", "salmon": "🐟", "tuna": "🐟", "shrimp": "🦐",
    "prawn": "🦐", "lobster": "🦞", "crab": "🦀", "squid": "🦑", "oyster": "🦪",
    "sushi": "🍣", "bento": "🍱",

    # Snacks & Desserts
    "chocolate": "🍫", "candy": "🍬", "cookie": "🍪", "cookies": "🍪", "cake": "🍰",
    "cupcake": "🧁", "pie": "🥧", "donut": "🍩", "doughnut": "🍩", "popcorn": "🍿",
    "potato chips": "🥔", "chips": "🍟", "french fries": "🍟", "pizza": "🍕",
    "burger": "🍔", "hamburger": "🍔", "sandwich": "🥪", "taco": "🌮", "burrito": "🌯",

    # Beverages
    "coffee": "☕", "espresso": "☕", "tea": "🍵", "green tea": "🍵", "boba": "🧋",
    "juice": "🧃", "orange juice": "🍊", "apple juice": "🧃", "soda": "🥤", "coke": "🥤",
    "water": "💧", "mineral water": "🧴", "beer": "🍺", "wine": "🍷", "champagne": "🍾",
    "cocktail": "🍸", "whiskey": "🥃",

    # Condiments, Spices & Pantry Staples
    "salt": "🧂", "sugar": "🍯", "honey": "🍯", "olive oil": "🫒", "oil": "🫗",
    "ketchup": "🍅", "mustard": "🌭", "mayonnaise": "🥚", "sauce": "🥫", "canned food": "🥫",
    "soup": "🍲", "curry": "🍛", "jam": "🍯", "syrup": "🥞", "vinegar": "🫗", "nuts": "🥜"
}

# Category level default fallback emojis
CATEGORY_EMOJI_MAP = {
    "produce": "🥦",
    "fruits": "🍎",
    "vegetables": "🥕",
    "dairy": "🧀",
    "dairy & eggs": "🥛",
    "meat": "🥩",
    "meat & poultry": "🍗",
    "seafood": "🐟",
    "bakery": "🍞",
    "grains & pasta": "🍝",
    "beverages": "🥤",
    "drinks": "🧃",
    "frozen": "🧊",
    "pantry": "🥫",
    "canned goods": "🥫",
    "snacks": "🍿",
    "sweets & desserts": "🍰",
    "condiments & spices": "🧂",
    "other": "📦"
}

def get_food_emoji(name: str, category: str = "") -> str:
    """
    Finds the best matching emoji for a given food item name and category.
    """
    if not name:
        return CATEGORY_EMOJI_MAP.get(category.lower().strip(), "📦")
    
    clean_name = name.lower().strip()
    
    # 1. Exact match
    if clean_name in FOOD_EMOJI_MAP:
        return FOOD_EMOJI_MAP[clean_name]
    
    # 2. Check key phrases inside clean_name
    for key, emoji in FOOD_EMOJI_MAP.items():
        if key in clean_name or clean_name in key:
            return emoji
            
    # 3. Check individual words
    words = clean_name.split()
    for word in words:
        if word in FOOD_EMOJI_MAP:
            return FOOD_EMOJI_MAP[word]
            
    # 4. Fallback to category emoji
    clean_cat = category.lower().strip() if category else ""
    for cat_key, emoji in CATEGORY_EMOJI_MAP.items():
        if cat_key in clean_cat:
            return emoji
            
    return "📦"
