from src.nutrition.usda_api import get_food_nutrition


def analyze_food_predictions(predictions, min_confidence=10):
    results = []

    for item in predictions:
        food = item["food"]
        confidence = item["confidence"]

        if confidence < min_confidence:
            continue

        nutrition = get_food_nutrition(food)

        results.append({
            "predicted_food": food,
            "matched_food": nutrition["description"] if nutrition else None,
            "confidence": confidence,
            "nutrition_found": nutrition is not None,
            "nutrition": nutrition
        })

    return results