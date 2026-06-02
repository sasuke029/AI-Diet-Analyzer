import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("USDA_API_KEY", "")

USDA_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"


def search_food(query, page_size=10):
    params = {
        "query": query,
        "api_key": API_KEY,
        "pageSize": page_size
    }

    try:
        response = requests.get(USDA_URL, params=params, timeout=10)

        if response.status_code != 200:
            print(f"USDA failed for '{query}' with status {response.status_code}")
            return []

        data = response.json()
        return data.get("foods", [])

    except requests.RequestException as e:
        print(f"USDA request error for '{query}': {e}")
        return []


def extract_nutrients(food_item):
    result = {
        "description": food_item.get("description", "Unknown"),
        "calories": None,
        "protein": None,
        "carbs": None,
        "fat": None
    }

    for nutrient in food_item.get("foodNutrients", []):
        name = nutrient.get("nutrientName", "").lower()
        number = str(nutrient.get("nutrientNumber", ""))
        value = nutrient.get("value")

        if value is None:
            continue

        if number == "1008" or "energy" in name:
            result["calories"] = value

        elif number == "1003" or "protein" in name:
            result["protein"] = value

        elif number == "1005" or "carbohydrate" in name:
            result["carbs"] = value

        elif number == "1004" or "total lipid" in name or "fat" in name:
            result["fat"] = value

    return result


def nutrition_score(nutrition):
    score = 0

    for key in ["calories", "protein", "carbs", "fat"]:
        if nutrition[key] is not None:
            score += 1

    return score


def get_food_nutrition(food_name):
    food_name = food_name.lower().strip()

    fallback_queries = {
        "pizza": ["pizza", "cheese pizza", "pepperoni pizza"],
        "gnocchi": ["gnocchi", "potato gnocchi", "pasta"],
        "paella": ["paella", "rice dish", "seafood rice"],
        "lasagna": ["lasagna", "lasagna with meat", "pasta casserole"]
    }

    queries = fallback_queries.get(food_name, [food_name])

    best_nutrition = None
    best_score = 0

    for query in queries:
        foods = search_food(query, page_size=10)

        for food in foods:
            nutrition = extract_nutrients(food)
            score = nutrition_score(nutrition)

            if score > best_score:
                best_score = score
                best_nutrition = nutrition

            if score == 4:
                return nutrition

    return best_nutrition