from difflib import get_close_matches

FOOD_DATABASE = {
    "pizza": {"calories": 266, "protein": 11, "carbs": 33, "fat": 10},
    "hamburger": {"calories": 295, "protein": 17, "carbs": 30, "fat": 12},
    "fried_rice": {"calories": 163, "protein": 5, "carbs": 28, "fat": 4},
    "salad": {"calories": 33, "protein": 2, "carbs": 6, "fat": 0.4},
    "omelette": {"calories": 154, "protein": 11, "carbs": 1, "fat": 11},
    "sushi": {"calories": 145, "protein": 6, "carbs": 28, "fat": 1},
    "ramen": {"calories": 436, "protein": 10, "carbs": 60, "fat": 16},
    "steak": {"calories": 271, "protein": 25, "carbs": 0, "fat": 19},
    "ice_cream": {"calories": 207, "protein": 3.5, "carbs": 24, "fat": 11},
    "apple_pie": {"calories": 237, "protein": 2, "carbs": 34, "fat": 11},
    "dumplings": {"calories": 195, "protein": 8, "carbs": 28, "fat": 6},
    "gyoza": {"calories": 195, "protein": 8, "carbs": 28, "fat": 6},
    "spring_rolls": {"calories": 165, "protein": 4, "carbs": 22, "fat": 7},
    "fried_chicken": {"calories": 298, "protein": 25, "carbs": 10, "fat": 18},
    "chicken_curry": {"calories": 150, "protein": 12, "carbs": 8, "fat": 8},
    "pad_thai": {"calories": 220, "protein": 11, "carbs": 34, "fat": 6},
    "tacos": {"calories": 226, "protein": 11, "carbs": 20, "fat": 11},
    "burrito": {"calories": 290, "protein": 14, "carbs": 38, "fat": 9},
    "pasta": {"calories": 220, "protein": 8, "carbs": 43, "fat": 1},
    "soup": {"calories": 60, "protein": 4, "carbs": 8, "fat": 2},
    "sandwich": {"calories": 250, "protein": 12, "carbs": 30, "fat": 9},
    "waffles": {"calories": 291, "protein": 8, "carbs": 37, "fat": 13},
    "pancakes": {"calories": 227, "protein": 6, "carbs": 34, "fat": 8},
    "french_toast": {"calories": 229, "protein": 8, "carbs": 28, "fat": 9},
    "eggs_benedict": {"calories": 290, "protein": 15, "carbs": 16, "fat": 18},
    "hot_dog": {"calories": 290, "protein": 11, "carbs": 23, "fat": 17},
    "nachos": {"calories": 306, "protein": 7, "carbs": 35, "fat": 16},
    "cheesecake": {"calories": 321, "protein": 6, "carbs": 26, "fat": 22},
    "chocolate_cake": {"calories": 371, "protein": 4, "carbs": 50, "fat": 18},
    "donuts": {"calories": 424, "protein": 5, "carbs": 51, "fat": 23},
    "french_fries": {"calories": 312, "protein": 4, "carbs": 41, "fat": 15},
    "onion_rings": {"calories": 352, "protein": 5, "carbs": 42, "fat": 19},
    # nuts & seeds
    "mixed_nuts": {"calories": 607, "protein": 14, "carbs": 21, "fat": 54},
    "cashews": {"calories": 553, "protein": 18, "carbs": 30, "fat": 44},
    "almonds": {"calories": 579, "protein": 21, "carbs": 22, "fat": 50},
    "peanuts": {"calories": 567, "protein": 26, "carbs": 16, "fat": 49},
    "walnuts": {"calories": 654, "protein": 15, "carbs": 14, "fat": 65},
    "pistachios": {"calories": 562, "protein": 20, "carbs": 28, "fat": 45},
    "hazelnuts": {"calories": 628, "protein": 15, "carbs": 17, "fat": 61},
    "peanut_butter": {"calories": 588, "protein": 25, "carbs": 20, "fat": 50},
    # fruits
    "banana": {"calories": 89, "protein": 1, "carbs": 23, "fat": 0.3},
    "apple": {"calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2},
    "orange": {"calories": 47, "protein": 1, "carbs": 12, "fat": 0.1},
    "grapes": {"calories": 69, "protein": 0.7, "carbs": 18, "fat": 0.2},
    "strawberries": {"calories": 32, "protein": 0.7, "carbs": 8, "fat": 0.3},
    # dairy & eggs
    "yogurt": {"calories": 61, "protein": 10, "carbs": 4, "fat": 0.7},
    "cheese": {"calories": 402, "protein": 25, "carbs": 1, "fat": 33},
    "milk": {"calories": 61, "protein": 3, "carbs": 5, "fat": 3},
    "boiled_egg": {"calories": 155, "protein": 13, "carbs": 1, "fat": 11},
    # proteins
    "chicken_breast": {"calories": 165, "protein": 31, "carbs": 0, "fat": 4},
    "salmon": {"calories": 208, "protein": 20, "carbs": 0, "fat": 13},
    "tuna": {"calories": 132, "protein": 28, "carbs": 0, "fat": 1},
    "tofu": {"calories": 76, "protein": 8, "carbs": 2, "fat": 4},
    # grains & carbs
    "rice": {"calories": 130, "protein": 3, "carbs": 28, "fat": 0.3},
    "bread": {"calories": 265, "protein": 9, "carbs": 49, "fat": 3},
    "oatmeal": {"calories": 68, "protein": 2, "carbs": 12, "fat": 1},
}


def normalize_food_name(food_name):
    return food_name.lower().strip().replace(" ", "_")


def get_nutrition(food_name):
    key = normalize_food_name(food_name)

    if key in FOOD_DATABASE:
        return {
            "matched_food": key,
            "nutrition": FOOD_DATABASE[key],
            "match_type": "exact"
        }

    close_matches = get_close_matches(
        key,
        FOOD_DATABASE.keys(),
        n=1,
        cutoff=0.65
    )

    if close_matches:
        matched_key = close_matches[0]
        return {
            "matched_food": matched_key,
            "nutrition": FOOD_DATABASE[matched_key],
            "match_type": "fuzzy"
        }

    return None