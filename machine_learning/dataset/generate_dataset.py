"""Deterministic dataset generator for FoodWise (80 outlets, 744 dishes, 100 users)."""

from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

DATASET_DIR = Path(__file__).resolve().parent
FOOD_IMAGES_DIR = DATASET_DIR.parent.parent / "frontend" / "public" / "images" / "food"
SEED = 42


def resolve_food_image(food_name: str, cuisine: str, category: str) -> str:
    """Resolve an appropriate local dish image asset (.jpg preferred if generated, else .svg)."""
    text = f"{food_name} {cuisine} {category}".lower()

    if "dosa" in text or "pesarattu" in text or "uttapam" in text:
        stem = "dosa"
    elif "idli" in text or "vada" in text or "pongal" in text or "curd rice" in text:
        stem = "idli-vada"
    elif "biryani" in text or "jeera rice" in text or "khichdi" in text or "sangati" in text:
        stem = "biryani"
    elif "pizza" in text:
        stem = "pizza"
    elif "pasta" in text or "penne" in text or "alfredo" in text or "fusilli" in text or "lasagna" in text:
        stem = "pasta"
    elif "noodle" in text or "fried rice" in text or "manchurian" in text or "chilli" in text or "chinese" in text:
        stem = "chinese-wok"
    elif "burger" in text or "wrap" in text or "roll" in text or "sandwich" in text or "pita" in text or "fries" in text:
        stem = "burger-wrap"
    elif "salad" in text or "buddha" in text or "avocado" in text or "smoothie" in text or "bowl" in text:
        stem = "salad-bowl"
    elif "soup" in text:
        stem = "soup-bowl"
    elif "jamun" in text or "rasmalai" in text or "meetha" in text or "payasam" in text or "tukda" in text or "ladoo" in text or "falooda" in text:
        stem = "gulab-jamun"
    elif "brownie" in text or "gelato" in text or "tiramisu" in text or "custard" in text or "cake" in text or "shake" in text:
        stem = "chocolate-dessert"
    elif "thali" in text or "meals" in text or "feast" in text or "platter" in text or "catering" in text or "party" in text:
        stem = "thali-meals"
    elif "chicken" in text or "mutton" in text or "fish" in text or "kodi" in text:
        stem = "chicken-grill" if ("grill" in text or "roast" in text or "wings" in text or "fish" in text) else "curry-naan"
    else:
        stem = "curry-naan"

    if (FOOD_IMAGES_DIR / f"{stem}.jpg").exists():
        return f"/images/food/{stem}.jpg"
    return f"/images/food/{stem}.svg"


CITY_HUBS: Dict[str, Tuple[float, float, List[str]]] = {
    "Kurnool": (
        15.8281,
        78.0373,
        [
            "Rajvihar Circle", "Bellary Chowrasta", "Nandyal Checkpost", "Budhwarpet",
            "C-Camp", "Kallur", "Kurnool Fort", "Joharapuram",
            "Gayatri Estate", "Ashok Nagar", "Venkata Ramana Colony", "Madhavi Nagar",
        ],
    ),
    "Hyderabad": (
        17.3850,
        78.4867,
        ["Banjara Hills", "Madhapur", "Jubilee Hills", "Kukatpally", "Begumpet", "Gachibowli", "Ameerpet", "Secunderabad"],
    ),
    "Vijayawada": (
        16.5062,
        80.6480,
        ["Benz Circle", "MG Road", "Patamata", "Governorpet", "Bhavanipuram", "Auto Nagar"],
    ),
    "Tirupati": (
        13.6288,
        79.4192,
        ["Korlagunta", "KT Road", "AIR Bypass Road", "Tilak Road", "Alipiri Road"],
    ),
    "Bengaluru": (
        12.9716,
        77.5946,
        ["Indiranagar", "Koramangala", "Jayanagar", "HSR Layout", "Malleshwaram", "Whitefield"],
    ),
}

RESTAURANT_PREFIXES = [
    "Sri Balaji", "Annapurna", "Rayalaseema", "Dakshin", "Udupi", "Nandi",
    "Kurnool", "Green Leaf", "Saffron", "Spice Route", "Tiffin", "Veggie Bowl",
    "Nawab", "Crust & Craft", "Wok Express", "Amma's", "Banjara", "Malgudi",
    "Deccan", "Pure Earth", "Royal", "Urban", "Heritage", "Fresh Bite",
    "Golden Spoon", "Tungabhadra", "Kaveri", "Bawarchi", "Paradise", "Aroma",
    "Swaad", "Curry Leaf", "Tandoor", "Bombay", "Madras", "Coastal",
    "Mint & Basil", "Guntur", "Vijayanagara", "Chutney",
]

RESTAURANT_SUFFIXES = [
    "Tiffins", "Bhavan", "Kitchen", "Bistro", "Diner",
    "Darbar", "Cafe", "Table", "Palace", "Express", "Hub", "House",
]

CUISINE_DISH_CATALOG: Dict[str, List[Tuple[str, str, str, int, str, str]]] = {
    "South Indian": [
        ("Masala Dosa", "Breakfast", "Veg", 75, "fermented rice batter, potato masala, mustard seeds, curry leaves, ghee", "comfort"),
        ("Rava Dosa", "Breakfast", "Veg", 85, "semolina, rice flour, cumin, green chilli, onions, coriander", "comfort"),
        ("Ghee Roast Dosa", "Breakfast", "Veg", 95, "crispy dosa batter, clarified butter, gun powder spice, chutney", "comfort"),
        ("Idli Vada Combo", "Breakfast", "Vegan", 60, "steamed rice cakes, lentil fritters, coconut chutney, sambar", "comfort healthy"),
        ("Ven Pongal", "Breakfast", "Veg", 70, "rice, yellow moong dal, black pepper, cumin, cashews, ghee", "comfort"),
        ("Pesarattu Upma", "Breakfast", "Vegan", 80, "green moong dal crepe, semolina upma, ginger, green chilli", "healthy comfort spicy"),
        ("Andhra Karam Dosa", "Breakfast", "Vegan", 90, "crispy rice dosa, fiery red chilli garlic karam chutney, onions", "spicy comfort"),
        ("Rayalaseema Ragi Sangati", "Main Course", "Vegan", 140, "finger millet balls, spicy lentil curry, sesame oil, garlic", "comfort healthy spicy"),
        ("Andhra Veg Meals", "Thali", "Veg", 150, "steamed rice, pappu, sambar, rasam, poriyal, curd, papad", "comfort"),
        ("Curd Rice", "Rice", "Veg", 75, "soft cooked rice, yogurt, mustard seeds, pomegranate, curry leaves", "comfort healthy"),
        ("Chettinad Chicken Curry", "Main Course", "Non-Veg", 220, "chicken, roasted coconut, black pepper, fennel, star anise, curry leaves", "spicy"),
        ("Natu Kodi Pulusu & Ragi Sangati", "Main Course", "Non-Veg", 250, "country chicken, red chillies, coriander seeds, tamarind, millet", "spicy comfort"),
        ("Gongura Mutton Biryani", "Biryani", "Non-Veg", 290, "basmati rice, tender mutton, sorrel leaves, saffron, whole spices", "spicy"),
        ("Chicken Ghee Roast", "Starter", "Non-Veg", 230, "succulent chicken, roasted red chillies, clarified butter, curry leaves", "spicy comfort"),
        ("Egg Dosa", "Breakfast", "Non-Veg", 95, "crispy dosa topped with spiced beaten egg, black pepper, onions", "comfort"),
        ("Payasam Bowl", "Dessert", "Veg", 65, "vermicelli, milk, cardamom, roasted cashews, raisins, sugar", "sweet comfort"),
    ],
    "North Indian": [
        ("Paneer Butter Masala", "Main Course", "Veg", 180, "cottage cheese, tomato puree, butter, cream, kasuri methi", "comfort"),
        ("Dal Tadka", "Main Course", "Vegan", 130, "yellow lentils, cumin, garlic, dried red chilli, turmeric, coriander", "comfort healthy"),
        ("Chole Bhature", "Main Course", "Veg", 130, "spiced chickpeas, puffed fried bread, pickled onions, amchur", "comfort spicy"),
        ("Veg Dum Biryani", "Biryani", "Vegan", 160, "basmati rice, mixed vegetables, mint, saffron, whole garam masala", "spicy comfort"),
        ("Palak Paneer", "Main Course", "Veg", 175, "spinach puree, cottage cheese cubes, garlic, cumin, ginger", "healthy comfort"),
        ("Rajma Chawal Bowl", "Rice", "Vegan", 135, "red kidney beans, tomato gravy, cumin steamed rice, onion rings", "comfort healthy"),
        ("Butter Chicken", "Main Course", "Non-Veg", 230, "tandoori chicken, velvety tomato makhani gravy, butter, fenugreek", "comfort"),
        ("Hyderabadi Chicken Biryani", "Biryani", "Non-Veg", 220, "long grain basmati rice, marinated chicken, fried onions, mint, saffron", "spicy comfort"),
        ("Chicken Tikka Masala", "Main Course", "Non-Veg", 240, "chargrilled chicken tikka, spiced onion tomato masala, cream", "spicy comfort"),
        ("Mutton Rogan Josh", "Main Course", "Non-Veg", 280, "slow-braised lamb, Kashmiri red chilli, fennel, ginger, yogurt", "spicy"),
        ("Egg Curry & Jeera Rice", "Combo", "Non-Veg", 165, "boiled eggs simmered in spiced onion gravy with cumin basmati rice", "comfort spicy"),
        ("Tandoori Paneer Tikka", "Starter", "Veg", 185, "chargrilled cottage cheese, yogurt marinade, bell peppers, chaat masala", "spicy healthy"),
        ("Kadai Mushroom", "Main Course", "Vegan", 170, "button mushrooms, capsicum, crushed coriander, tomato onion masala", "spicy"),
        ("Shahi Tukda", "Dessert", "Veg", 95, "toasted brioche, saffron thickened milk, pistachios, cardamom", "sweet comfort"),
    ],
    "Italian": [
        ("Paneer Tikka Pizza", "Pizza", "Veg", 190, "hand-tossed dough, mozzarella, spiced paneer, red onions, oregano", "comfort spicy"),
        ("Margherita Pizza", "Pizza", "Veg", 165, "san marzano tomato sauce, fresh mozzarella, sweet basil, olive oil", "comfort"),
        ("Vegan Roasted Veggie Pizza", "Pizza", "Vegan", 200, "thin crust, tomato basil sauce, zucchini, olives, bell peppers, cashew cheese", "healthy comfort"),
        ("Penne Arrabbiata", "Pasta", "Vegan", 175, "penne pasta, spicy garlic tomato chili sauce, parsley, olive oil", "spicy comfort"),
        ("Creamy Alfredo Pasta", "Pasta", "Veg", 195, "fettuccine, parmesan cream sauce, garlic, broccoli, black pepper", "comfort"),
        ("Pesto Fusilli Bowl", "Pasta", "Veg", 210, "fusilli, basil pine nut pesto, cherry tomatoes, olive oil", "healthy"),
        ("Chicken Pepperoni Pizza", "Pizza", "Non-Veg", 240, "crispy crust, mozzarella, smoked chicken pepperoni, chili flakes", "spicy comfort"),
        ("Peri Peri Chicken Pasta", "Pasta", "Non-Veg", 220, "penne pasta, fiery peri peri grilled chicken, garlic tomato cream", "spicy comfort"),
        ("Classic Chicken Lasagna", "Main Course", "Non-Veg", 250, "layered pasta sheets, minced chicken ragu, bechamel, mozzarella", "comfort"),
        ("Grilled Chicken Herb Pizza", "Pizza", "Non-Veg", 230, "stone-baked crust, herb roasted chicken, caramelized onions, olives", "comfort healthy"),
        ("Tiramisu Cup", "Dessert", "Veg", 130, "espresso soaked sponge, mascarpone cream, dark cocoa dusting", "sweet comfort"),
    ],
    "Chinese": [
        ("Veg Hakka Noodles", "Noodles", "Vegan", 130, "wok-tossed noodles, cabbage, carrots, soy sauce, spring onions", "comfort"),
        ("Schezwan Fried Rice", "Rice", "Vegan", 140, "steamed rice, fiery schezwan chili paste, garlic, bell peppers", "spicy comfort"),
        ("Gobi Manchurian", "Starter", "Vegan", 135, "crispy cauliflower florets, ginger garlic soy glaze, scallions", "spicy comfort"),
        ("Chilli Paneer Dry", "Starter", "Veg", 170, "crispy cottage cheese, green chillies, soy sauce, capsicum", "spicy"),
        ("Chicken Manchurian Noodles", "Noodles", "Non-Veg", 185, "noodles, tender chicken dumplings, garlic soy chili sauce", "spicy comfort"),
        ("Schezwan Chicken Fried Rice", "Rice", "Non-Veg", 190, "wok-fried rice, diced chicken, egg, fiery schezwan chilli sauce", "spicy comfort"),
        ("Chilli Chicken Gravy", "Main Course", "Non-Veg", 210, "crispy chicken cubes, green chillies, soy garlic pepper sauce", "spicy"),
        ("Chicken Clear Noodle Soup", "Soup", "Non-Veg", 145, "slow-simmered chicken broth, soft noodles, bok choy, ginger", "comfort healthy"),
        ("Hot and Sour Veg Soup", "Soup", "Vegan", 95, "tofu, shiitake mushrooms, bamboo shoots, white pepper, vinegar", "healthy spicy"),
        ("Crispy Honey Chilli Potato", "Starter", "Vegan", 140, "fried potato fingers, sesame seeds, sweet chili garlic glaze", "sweet spicy"),
    ],
    "Fast Food": [
        ("Classic Veg Burger", "Burger", "Veg", 100, "crispy vegetable patty, lettuce, tomato, cheddar, sesame bun", "comfort"),
        ("Spicy Paneer Wrap", "Wrap", "Veg", 120, "tortilla wrap, grilled paneer, chipotle mayo, shredded cabbage", "spicy comfort"),
        ("Vegan Falafel Pita", "Wrap", "Vegan", 130, "chickpea falafel, hummus, pickled turnip, tahini, pita bread", "healthy comfort"),
        ("Loaded Peri Peri Fries", "Sides", "Vegan", 95, "crispy potato fries, african peri peri spice, herbs", "spicy"),
        ("Grilled Chicken Club Sandwich", "Sandwich", "Non-Veg", 160, "toasted bread, grilled chicken breast, egg, lettuce, mustard", "comfort healthy"),
        ("Crispy Chicken Burger", "Burger", "Non-Veg", 145, "fried spiced chicken fillet, coleslaw, pickles, brioche bun", "comfort spicy"),
        ("Fiery Nashville Chicken Wings", "Starter", "Non-Veg", 195, "crispy chicken wings tossed in cayenne garlic hot glaze", "spicy"),
        ("Chicken Shawarma Roll", "Wrap", "Non-Veg", 140, "roasted spiced chicken strips, garlic toum, pickled veggies, pita", "comfort spicy"),
        ("Cheese Corn Sandwich", "Sandwich", "Veg", 90, "sweet corn, melted mozzarella, oregano, grilled bread", "comfort"),
        ("Choco Hazelnut Shake", "Beverage", "Veg", 115, "chilled cocoa milkshake, roasted hazelnut, whipped cream", "sweet comfort"),
    ],
    "Healthy & Salads": [
        ("Quinoa Chickpea Power Bowl", "Salad", "Vegan", 170, "tri-color quinoa, roasted chickpeas, avocado, lemon tahini dressing", "healthy"),
        ("Kachumber Sprout Salad", "Salad", "Vegan", 85, "moong sprouts, cucumber, tomato, pomegranate, lemon, chaat masala", "healthy spicy"),
        ("Millet Khichdi Bowl", "Bowl", "Vegan", 130, "foxtail millet, moong dal, carrots, cumin, ginger, turmeric", "healthy comfort"),
        ("Mediterranean Greek Salad", "Salad", "Veg", 160, "cucumber, feta cheese, kalamata olives, cherry tomatoes, oregano", "healthy"),
        ("Grilled Tofu Buddha Bowl", "Bowl", "Vegan", 185, "brown rice, sesame tofu, edamame, steamed broccoli, miso dressing", "healthy comfort"),
        ("High-Protein Chicken Salad", "Salad", "Non-Veg", 205, "herb grilled chicken, baby spinach, boiled egg, olive oil vinaigrette", "healthy"),
        ("Peri Peri Grilled Chicken Bowl", "Bowl", "Non-Veg", 215, "brown rice, peri peri chicken breast, roasted peppers, corn salsa", "healthy spicy comfort"),
        ("Lemon Herb Fish & Quinoa", "Main Course", "Non-Veg", 240, "pan-seared white fish, lemon garlic herbs, steamed quinoa, greens", "healthy comfort"),
        ("Oats Berry Smoothie Bowl", "Breakfast", "Vegan", 145, "rolled oats, almond milk, blueberries, chia seeds, banana", "healthy sweet"),
        ("Avocado Sourdough Toast", "Breakfast", "Vegan", 165, "artisan sourdough, smashed avocado, chili flakes, microgreens", "healthy spicy"),
    ],
    "Desserts & Sweets": [
        ("Warm Gulab Jamun", "Dessert", "Veg", 75, "milk solids dumplings, cardamom rose sugar syrup, pistachios", "sweet comfort"),
        ("Double Ka Meetha", "Dessert", "Veg", 90, "fried bread pudding, saffron rabri, almonds, rose water", "sweet comfort"),
        ("Mango Chia Pudding", "Dessert", "Vegan", 110, "chia seeds, coconut milk, Alphonso mango puree, mint", "sweet healthy"),
        ("Belgian Dark Chocolate Brownie", "Dessert", "Veg", 125, "dark cocoa, walnuts, butter, espresso chocolate ganache", "sweet comfort"),
        ("Vegan Coconut Gelato", "Dessert", "Vegan", 120, "organic coconut cream, vanilla bean, toasted coconut flakes", "sweet"),
        ("Rasmalai Duo", "Dessert", "Veg", 105, "soft cottage cheese patties, chilled saffron milk, pistachios", "sweet comfort"),
        ("Kulfi Falooda", "Dessert", "Veg", 115, "cardamom kulfi, vermicelli, basil seeds, rose syrup", "sweet"),
        ("Ragi Jaggery Ladoo", "Dessert", "Vegan", 65, "roasted finger millet, organic jaggery, sesame, cardamom", "sweet healthy"),
        ("Spiced Ginger Jaggery Cake", "Dessert", "Vegan", 95, "whole wheat, fresh ginger spice, organic jaggery, cinnamon", "sweet spicy"),
        ("Eggnog Caramel Custard", "Dessert", "Non-Veg", 120, "rich baked egg custard, caramelized sugar glaze, Madagascar vanilla", "sweet comfort"),
    ],
}

GROUP_FEAST_CATALOG: List[Tuple[str, str, str, str, int, str, str]] = [
    ("Royal Family Biryani Handi (Serves 6)", "North Indian", "Party Pack", "Non-Veg", 1450, "basmati rice, saffron chicken, boiled eggs, raita, salan", "spicy comfort"),
    ("Grand South Indian Banana Leaf Feast (Serves 10)", "South Indian", "Thali", "Veg", 2800, "assorted dosas, idlis, pongal, sambar, payasam, sweets", "comfort"),
    ("Vegan Wellness Corporate Lunch Box (Serves 12)", "Healthy & Salads", "Party Pack", "Vegan", 3600, "quinoa bowls, falafel wraps, sprout salads, chia puddings", "healthy"),
    ("Chef Signature Celebration Banquet (Serves 25)", "North Indian", "Catering", "Non-Veg", 9500, "tandoori platters, butter chicken, biryani handis, naan, gulab jamun", "comfort spicy"),
    ("Mega Veg Heritage Catering Feast (Serves 40)", "South Indian", "Catering", "Veg", 14500, "live dosa counter, idli vada, Andhra meals, rasmalai, filter coffee", "comfort sweet"),
    ("Grand Gala Multi-Cuisine Party Pack (Serves 50)", "Italian", "Catering", "Veg", 18500, "artisan pizzas, pasta trays, hakka noodles, brownies, gelato", "comfort sweet"),
]

CUISINE_LIST = list(CUISINE_DISH_CATALOG.keys())


def _password_hash(raw: str) -> str:
    salt = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
    dk = hashlib.pbkdf2_hmac("sha256", raw.encode("utf-8"), salt.encode("utf-8"), 10000)
    return f"pbkdf2_sha256$10000${salt}${dk.hex()}"


def generate_all_datasets(output_dir: Path = DATASET_DIR) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate 80 restaurants, 744 dishes, 100 users, and ratings CSV files."""
    rng = random.Random(SEED)
    np_rng = np.random.default_rng(SEED)
    output_dir.mkdir(parents=True, exist_ok=True)

    restaurants_rows: List[dict] = []
    city_distribution = (
        ["Kurnool"] * 40
        + ["Hyderabad"] * 12
        + ["Vijayawada"] * 10
        + ["Tirupati"] * 9
        + ["Bengaluru"] * 9
    )

    used_names = set()
    for idx, city in enumerate(city_distribution, start=1):
        base_lat, base_lng, areas = CITY_HUBS[city]
        area = areas[(idx - 1) % len(areas)]
        lat_offset = float(np_rng.uniform(-0.048, 0.048))
        lng_offset = float(np_rng.uniform(-0.048, 0.048))
        primary_cuisine = CUISINE_LIST[(idx - 1) % len(CUISINE_LIST)]

        for attempt in range(80):
            prefix = RESTAURANT_PREFIXES[(idx + attempt * 3) % len(RESTAURANT_PREFIXES)]
            suffix = RESTAURANT_SUFFIXES[(idx * 2 + attempt) % len(RESTAURANT_SUFFIXES)]
            name = f"{prefix} {suffix}"
            if name not in used_names:
                used_names.add(name)
                break
        else:
            name = f"FoodWise Kitchen {idx}"

        price_tier = int(rng.choice([120, 150, 180, 210, 250]))
        restaurants_rows.append(
            {
                "restaurant_id": idx,
                "name": name,
                "location": f"{area}, {city}",
                "city": city,
                "latitude": round(base_lat + lat_offset, 6),
                "longitude": round(base_lng + lng_offset, 6),
                "cuisine": primary_cuisine,
                "average_rating": round(float(np_rng.uniform(3.9, 4.9)), 2),
                "price_range": price_tier,
                "description": f"Popular {primary_cuisine} outlet in {area}, {city} serving Veg, Vegan & Non-Veg favourites.",
            }
        )

    restaurants_df = pd.DataFrame(restaurants_rows)

    food_rows: List[dict] = []
    food_id = 1
    for _, rest in restaurants_df.iterrows():
        rest_id = int(rest["restaurant_id"])
        primary = rest["cuisine"]
        secondary = CUISINE_LIST[(rest_id + 1) % len(CUISINE_LIST)]
        tertiary = CUISINE_LIST[(rest_id + 3) % len(CUISINE_LIST)]

        primary_pool = CUISINE_DISH_CATALOG[primary]
        secondary_pool = CUISINE_DISH_CATALOG[secondary]
        tertiary_pool = CUISINE_DISH_CATALOG[tertiary]
        desserts_pool = CUISINE_DISH_CATALOG["Desserts & Sweets"]

        prim_veg = [d for d in primary_pool if d[2] == "Veg"] or primary_pool
        prim_vegan = [d for d in primary_pool if d[2] == "Vegan"] or primary_pool
        prim_nonveg = [d for d in primary_pool if d[2] == "Non-Veg"] or primary_pool
        sec_nonveg = [d for d in secondary_pool if d[2] == "Non-Veg"] or secondary_pool
        sec_vegan = [d for d in secondary_pool if d[2] == "Vegan"] or secondary_pool

        chosen_dishes = [
            (primary, prim_veg[rest_id % len(prim_veg)]),
            (primary, prim_veg[(rest_id + 1) % len(prim_veg)]),
            (primary, prim_vegan[rest_id % len(prim_vegan)]),
            (primary, prim_nonveg[rest_id % len(prim_nonveg)]),
            (primary, prim_nonveg[(rest_id + 1) % len(prim_nonveg)]),
            (secondary, secondary_pool[rest_id % len(secondary_pool)]),
            (secondary, sec_nonveg[rest_id % len(sec_nonveg)]),
            (secondary, sec_vegan[rest_id % len(sec_vegan)]),
            (
                "Desserts & Sweets" if rest_id % 2 == 0 else tertiary,
                desserts_pool[rest_id % len(desserts_pool)]
                if rest_id % 2 == 0
                else tertiary_pool[rest_id % len(tertiary_pool)],
            ),
        ]

        for cuisine_name, dish in chosen_dishes:
            food_name, category, dietary_type, base_price, ingredients, mood_tags = dish
            price_factor = rng.choice([0.85, 0.95, 1.0, 1.05, 1.15])
            price = max(35, int(round((base_price * price_factor) / 5.0) * 5))
            food_rows.append(
                {
                    "food_id": food_id,
                    "restaurant_id": rest_id,
                    "food_name": food_name,
                    "category": category,
                    "cuisine": cuisine_name,
                    "price": price,
                    "dietary_type": dietary_type,
                    "ingredients": ingredients,
                    "mood_tags": mood_tags,
                    "image_url": resolve_food_image(food_name, cuisine_name, category),
                    "average_rating": round(float(np_rng.uniform(3.7, 4.9)), 2),
                }
            )
            food_id += 1

    for feast_idx, feast in enumerate(GROUP_FEAST_CATALOG):
        f_name, f_cuisine, f_cat, f_diet, f_price, f_ing, f_mood = feast
        for city_offset in [1, 15, 41, 53]:
            rest_id = ((city_offset + feast_idx) % len(restaurants_df)) + 1
            food_rows.append(
                {
                    "food_id": food_id,
                    "restaurant_id": rest_id,
                    "food_name": f_name,
                    "category": f_cat,
                    "cuisine": f_cuisine,
                    "price": f_price,
                    "dietary_type": f_diet,
                    "ingredients": f_ing,
                    "mood_tags": f_mood,
                    "image_url": resolve_food_image(f_name, f_cuisine, f_cat),
                    "average_rating": round(float(np_rng.uniform(4.3, 4.9)), 2),
                }
            )
            food_id += 1

    food_df = pd.DataFrame(food_rows)
    assert len(food_df) == 744, f"Expected 744 dishes, got {len(food_df)}"

    personas = [
        {"fav_cuisines": ["South Indian", "Desserts & Sweets"], "dietary": "Veg", "budget": 200, "disliked_cuisines": ["Fast Food"]},
        {"fav_cuisines": ["North Indian", "South Indian", "Chinese"], "dietary": "Non-Veg", "budget": 280, "disliked_cuisines": ["Healthy & Salads"]},
        {"fav_cuisines": ["Healthy & Salads", "South Indian"], "dietary": "Vegan", "budget": 220, "disliked_cuisines": ["Fast Food"]},
        {"fav_cuisines": ["Italian", "Fast Food", "Desserts & Sweets"], "dietary": "Veg", "budget": 240, "disliked_cuisines": []},
        {"fav_cuisines": ["Chinese", "Fast Food"], "dietary": "Non-Veg", "budget": 220, "disliked_cuisines": []},
        {"fav_cuisines": ["Desserts & Sweets", "North Indian", "South Indian"], "dietary": "Veg", "budget": 200, "disliked_cuisines": []},
    ]

    first_names = [
        "Aarav", "Ananya", "Karthik", "Divya", "Rohan", "Sneha", "Vikram", "Pooja",
        "Sai", "Lakshmi", "Nikhil", "Meghana", "Arjun", "Kavya", "Pranav", "Harika",
        "Teja", "Swathi", "Varun", "Neha",
    ]
    last_names = ["Reddy", "Sharma", "Rao", "Naidu", "Verma", "Iyer", "Patel", "Nair", "Goud", "Kumar"]

    demo_hash = _password_hash("foodwise123")
    users_rows: List[dict] = [
        {
            "user_id": 1,
            "name": "Ananya Reddy",
            "email": "ananya@foodwise.ai",
            "password_hash": demo_hash,
            "budget": 200,
            "dietary_type": "Veg",
            "favourite_cuisine": "South Indian, Desserts & Sweets",
            "location": "Kurnool",
            "latitude": 15.8281,
            "longitude": 78.0373,
            "persona_idx": 0,
        }
    ]

    for uid in range(2, 101):
        p_idx = (uid - 1) % len(personas)
        persona = personas[p_idx]
        city = "Kurnool" if uid <= 60 else list(CITY_HUBS.keys())[(uid - 60) % len(CITY_HUBS)]
        lat, lng, _ = CITY_HUBS[city]
        fname = first_names[(uid - 1) % len(first_names)]
        lname = last_names[(uid * 3) % len(last_names)]
        users_rows.append(
            {
                "user_id": uid,
                "name": f"{fname} {lname}",
                "email": f"user{uid}@foodwise.ai",
                "password_hash": demo_hash,
                "budget": int(persona["budget"] + rng.choice([-30, 0, 20, 50])),
                "dietary_type": persona["dietary"],
                "favourite_cuisine": ", ".join(persona["fav_cuisines"]),
                "location": city,
                "latitude": round(lat + float(np_rng.uniform(-0.02, 0.02)), 6),
                "longitude": round(lng + float(np_rng.uniform(-0.02, 0.02)), 6),
                "persona_idx": p_idx,
            }
        )

    users_df = pd.DataFrame(users_rows)

    ratings_rows: List[dict] = []
    rating_id = 1
    base_time = datetime(2026, 11, 1, 12, 0, 0)

    positive_reviews = [
        "Absolutely loved the flavour and portion size!",
        "Fresh, authentic taste and great value for money.",
        "Will definitely order this again—spot on seasoning.",
        "One of my top picks nearby, super comforting.",
    ]
    neutral_reviews = ["Decent dish, good for a quick bite.", "Nice presentation, balanced taste."]
    low_reviews = ["Not really my preferred flavour profile.", "A bit underwhelming compared to other options."]

    def _find_first_food(substr: str) -> int:
        kurnool_ids = set(restaurants_df[restaurants_df["city"] == "Kurnool"]["restaurant_id"])
        candidates = food_df[food_df["food_name"].str.contains(substr, case=False, na=False)]
        k_cand = candidates[candidates["restaurant_id"].isin(kurnool_ids)]
        return int((k_cand if not k_cand.empty else candidates).iloc[0]["food_id"])

    user1_seeds = [
        (_find_first_food("Masala Dosa"), 5, "Crispy golden masala dosa with authentic chutney and sambar!"),
        (_find_first_food("Idli Vada"), 4, "Soft steamed idlis and crunchy vada, great breakfast."),
        (_find_first_food("Classic Veg Burger"), 2, "Okay for fast food, but I prefer South Indian tiffins."),
        (_find_first_food("Paneer Tikka Pizza"), 2, "A bit heavy on cheese for my daily taste."),
        (_find_first_food("Ven Pongal"), 5, "Warm ghee pongal with cashews and pepper, pure comfort."),
    ]
    seen_user1 = set()
    for day_offset, (fid, score, rev) in enumerate(user1_seeds):
        if fid in seen_user1:
            continue
        seen_user1.add(fid)
        ratings_rows.append(
            {
                "rating_id": rating_id,
                "user_id": 1,
                "food_id": fid,
                "rating": score,
                "review": rev,
                "created_at": (base_time + timedelta(days=day_offset)).isoformat(),
            }
        )
        rating_id += 1

    for _, u in users_df[users_df["user_id"] > 1].iterrows():
        uid = int(u["user_id"])
        persona = personas[int(u["persona_idx"])]
        diet = u["dietary_type"]

        if diet == "Vegan":
            allowed_foods = food_df[food_df["dietary_type"] == "Vegan"]
        elif diet == "Veg":
            allowed_foods = food_df[food_df["dietary_type"].isin(["Veg", "Vegan"])]
        else:
            allowed_foods = food_df

        fav_foods = allowed_foods[allowed_foods["cuisine"].isin(persona["fav_cuisines"])]
        other_foods = allowed_foods[~allowed_foods["cuisine"].isin(persona["fav_cuisines"])]

        sampled_fav = fav_foods.sample(n=min(len(fav_foods), rng.randint(14, 18)), random_state=SEED + uid)
        sampled_other = other_foods.sample(n=min(len(other_foods), rng.randint(6, 9)), random_state=SEED + uid * 2)

        for idx_item, (_, item) in enumerate(pd.concat([sampled_fav, sampled_other]).iterrows()):
            is_fav = item["cuisine"] in persona["fav_cuisines"]
            is_disliked = item["cuisine"] in persona["disliked_cuisines"]
            within_budget = int(item["price"]) <= int(u["budget"]) + 30

            if is_fav and within_budget:
                score = rng.choices([4, 5, 3], weights=[0.4, 0.52, 0.08])[0]
            elif is_fav:
                score = rng.choices([4, 5, 3], weights=[0.5, 0.35, 0.15])[0]
            elif is_disliked:
                score = rng.choices([1, 2, 3], weights=[0.4, 0.45, 0.15])[0]
            else:
                score = rng.choices([2, 3, 4], weights=[0.3, 0.45, 0.25])[0]

            rev = rng.choice(positive_reviews if score >= 4 else (neutral_reviews if score == 3 else low_reviews))
            ratings_rows.append(
                {
                    "rating_id": rating_id,
                    "user_id": uid,
                    "food_id": int(item["food_id"]),
                    "rating": int(score),
                    "review": rev,
                    "created_at": (base_time + timedelta(days=rng.randint(0, 50), hours=idx_item)).isoformat(),
                }
            )
            rating_id += 1

    ratings_df = pd.DataFrame(ratings_rows)
    food_means = ratings_df.groupby("food_id")["rating"].mean().round(2)
    food_df["average_rating"] = food_df.apply(
        lambda r: float(food_means.get(r["food_id"], r["average_rating"])), axis=1
    )
    rest_means = food_df.merge(ratings_df, on="food_id").groupby("restaurant_id")["rating"].mean().round(2)
    restaurants_df["average_rating"] = restaurants_df.apply(
        lambda r: float(rest_means.get(r["restaurant_id"], r["average_rating"])), axis=1
    )

    users_export = users_df.drop(columns=["persona_idx"])
    restaurants_df.to_csv(output_dir / "restaurants.csv", index=False)
    food_df.to_csv(output_dir / "food_items.csv", index=False)
    users_export.to_csv(output_dir / "users.csv", index=False)
    ratings_df.to_csv(output_dir / "ratings.csv", index=False)

    return restaurants_df, food_df, users_export, ratings_df


if __name__ == "__main__":
    rest_df, f_df, u_df, r_df = generate_all_datasets()
    print(
        f"Generated datasets in {DATASET_DIR}: "
        f"{len(rest_df)} restaurants, {len(f_df)} food items, {len(u_df)} users, {len(r_df)} ratings."
    )
