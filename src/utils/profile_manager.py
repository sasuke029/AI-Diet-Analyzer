import json
import os
from datetime import datetime

PROFILES_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "data", "profiles.json")

ACTIVITY_MULTIPLIERS = {
    "sedentary":   1.2,
    "light":       1.375,
    "moderate":    1.55,
    "active":      1.725,
    "very_active": 1.9,
}

DEFAULT_TARGETS = {
    "muscle_gain": {"calories": 2800, "protein": 150, "carbs": 300, "fat": 80},
    "weight_loss":  {"calories": 1800, "protein": 120, "carbs": 150, "fat": 60},
    "general":      {"calories": 2200, "protein": 100, "carbs": 250, "fat": 70},
}


def _load() -> dict:
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, "r") as f:
            return json.load(f)
    return {}


def _save(profiles: dict):
    os.makedirs(os.path.dirname(PROFILES_FILE), exist_ok=True)
    with open(PROFILES_FILE, "w") as f:
        json.dump(profiles, f, indent=2)


def calculate_targets(age: int, weight_kg: float, height_cm: float, gender: str, activity_level: str, goal: str) -> dict:
    """Mifflin-St Jeor BMR → TDEE → goal-adjusted macro targets."""
    if gender == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    tdee = bmr * ACTIVITY_MULTIPLIERS.get(activity_level, 1.55)

    if goal == "muscle_gain":
        calories = tdee + 300
        protein = weight_kg * 2.0
    elif goal == "weight_loss":
        calories = tdee - 500
        protein = weight_kg * 1.8
    else:
        calories = tdee
        protein = weight_kg * 1.6

    remaining = calories - protein * 4
    carbs = (remaining * 0.57) / 4
    fat  = (remaining * 0.43) / 9

    return {
        "calories": round(calories),
        "protein":  round(protein),
        "carbs":    round(max(carbs, 0)),
        "fat":      round(max(fat, 0)),
    }


def create_profile(
    name: str,
    goal: str,
    targets: dict,
    age: int = None,
    weight_kg: float = None,
    height_cm: float = None,
    gender: str = None,
    activity_level: str = None,
) -> str:
    profiles = _load()
    profile_id = name.lower().strip().replace(" ", "_")

    base = profile_id
    i = 1
    while profile_id in profiles:
        profile_id = f"{base}_{i}"
        i += 1

    profiles[profile_id] = {
        "name": name,
        "goal": goal,
        "targets": targets,
        "age": age,
        "weight_kg": weight_kg,
        "height_cm": height_cm,
        "gender": gender,
        "activity_level": activity_level,
        "created_at": datetime.now().isoformat(),
    }
    _save(profiles)
    return profile_id


def get_profile(profile_id: str) -> dict | None:
    return _load().get(profile_id)


def list_profiles() -> dict:
    return _load()


def update_profile(profile_id: str, updates: dict):
    profiles = _load()
    if profile_id in profiles:
        profiles[profile_id].update(updates)
        _save(profiles)


def delete_profile(profile_id: str):
    profiles = _load()
    profiles.pop(profile_id, None)
    _save(profiles)
