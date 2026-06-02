import json
import os
from datetime import datetime, date

from src.nlp.meal_parser import parse_meal_text
from src.nutrition.usda_api import get_food_nutrition
from src.nutrition.food_database import get_nutrition as get_local_nutrition

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
_DEFAULT_LOG = os.path.join(DATA_DIR, "meal_log.json")


def _log_path(profile_id: str | None) -> str:
    if profile_id:
        logs_dir = os.path.join(DATA_DIR, "meal_logs")
        os.makedirs(logs_dir, exist_ok=True)
        return os.path.join(logs_dir, f"{profile_id}.json")
    return _DEFAULT_LOG


def _load_log(profile_id: str | None = None) -> dict:
    path = _log_path(profile_id)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}


def _save_log(log: dict, profile_id: str | None = None):
    path = _log_path(profile_id)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(log, f, indent=2)


def _scale_nutrition(nutrition: dict, grams: float) -> dict:
    """Scale per-100g nutrition to the actual portion size."""
    factor = grams / 100.0
    return {
        "description": nutrition.get("description", "Unknown"),
        "calories": round((nutrition["calories"] or 0) * factor, 1),
        "protein":  round((nutrition["protein"]  or 0) * factor, 1),
        "carbs":    round((nutrition["carbs"]    or 0) * factor, 1),
        "fat":      round((nutrition["fat"]      or 0) * factor, 1),
    }


def log_meal(text: str, meal_type: str = "meal", profile_id: str | None = None) -> dict:
    """Parse a free-text meal, look up nutrition, and append to the daily log."""
    foods = parse_meal_text(text)

    enriched = []
    total = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}

    for item in foods:
        nutrition = get_food_nutrition(item["food"])

        if nutrition is None:
            local = get_local_nutrition(item["food"])
            if local:
                n = local["nutrition"]
                nutrition = {
                    "description": local["matched_food"],
                    "calories": n.get("calories"),
                    "protein":  n.get("protein"),
                    "carbs":    n.get("carbs"),
                    "fat":      n.get("fat"),
                }

        grams = item["estimated_grams"] or 100.0

        if nutrition:
            scaled = _scale_nutrition(nutrition, grams)
            for key in total:
                total[key] += scaled[key]
        else:
            scaled = {"description": item["food"], "calories": None, "protein": None, "carbs": None, "fat": None}

        enriched.append({
            "food":            item["food"],
            "quantity":        item["quantity"],
            "unit":            item["unit"],
            "estimated_grams": grams,
            "nutrition":       scaled,
        })

    entry = {
        "meal_type":  meal_type,
        "text":       text,
        "timestamp":  datetime.now().isoformat(),
        "foods":      enriched,
        "total":      {k: round(v, 1) for k, v in total.items()},
    }

    today = date.today().isoformat()
    log = _load_log(profile_id)
    log.setdefault(today, []).append(entry)
    _save_log(log, profile_id)

    return entry


def get_daily_summary(day: str | None = None, profile_id: str | None = None) -> dict:
    """Return aggregated nutrition totals for a given day (default: today)."""
    target_day = day or date.today().isoformat()
    log = _load_log(profile_id)
    meals = log.get(target_day, [])

    totals = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
    for meal in meals:
        for key in totals:
            totals[key] += meal["total"].get(key, 0)

    return {
        "date":   target_day,
        "meals":  meals,
        "totals": {k: round(v, 1) for k, v in totals.items()},
    }
