import json
import ollama

_MODEL = "llama3.2"

_RESOLVE_PROMPT = (
    "You are a food identification assistant. "
    "Given a CNN model's prediction and an optional user description, "
    "return the single most accurate food name as a plain English string. "
    "If the user description clearly identifies a different food than the CNN prediction, trust the user description. "
    "Normalize to a simple name like 'mixed nuts', 'caesar salad', 'grilled chicken'. "
    "Respond ONLY with a JSON object: {\"food\": \"string\"}"
)

_SYSTEM_PROMPT = (
    "You are a nutrition assistant. Extract every food item from the user's meal description. "
    "For each food estimate the serving weight in grams using these common references: "
    "1 egg = 50g, 1 cup liquid = 240g, 1 cup oatmeal (cooked) = 240g, "
    "1 slice bread = 30g, 1 medium banana = 120g, 1 tbsp = 15g, 1 tsp = 5g, "
    "1 bowl = 300g, 1 plate = 350g, 1 glass = 240g. "
    "Normalize food names to simple English (e.g. 'scrambled eggs', 'oatmeal', 'orange juice'). "
    "If quantity is vague (e.g. 'some', 'a bit'), assume 1 standard serving. "
    "Respond ONLY with a JSON object, no explanation. Use this exact format: "
    '{"foods": [{"food": "string", "quantity": number, "unit": "string", "estimated_grams": number}]}'
)


def resolve_food_name(cnn_prediction: str, user_hint: str = "") -> str:
    """Use LLM to reconcile CNN prediction + user's text hint into one food name."""
    prompt = f"CNN predicted: '{cnn_prediction}'."
    if user_hint.strip():
        prompt += f" User says: '{user_hint.strip()}'."
    prompt += " What is the actual food?"

    try:
        response = ollama.chat(
            model=_MODEL,
            messages=[
                {"role": "system", "content": _RESOLVE_PROMPT},
                {"role": "user", "content": prompt},
            ],
            format="json",
        )
        data = json.loads(response.message.content)
        return data.get("food", cnn_prediction)
    except Exception:
        # If LLM fails, prefer user hint over CNN if provided
        return user_hint.strip() if user_hint.strip() else cnn_prediction


def parse_meal_text(text: str) -> list[dict]:
    """Parse a free-text meal description into structured food items.

    Returns a list of dicts with keys: food, quantity, unit, estimated_grams.
    """
    response = ollama.chat(
        model=_MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": f"Extract the food items from this meal: {text}"},
        ],
        format="json",
    )

    data = json.loads(response.message.content)
    return data["foods"]
