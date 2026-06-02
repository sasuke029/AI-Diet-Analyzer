from src.cv.food101_predictor import Food101Predictor
from src.nlp.meal_logger import log_meal, get_daily_summary
from src.nlp.meal_parser import resolve_food_name
from src.recommendation.recommendation_engine import generate_daily_recommendation

_predictor = None


def _get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = Food101Predictor()
    return _predictor


def predict_food(image_path: str, top_k: int = 3, min_confidence: float = 10.0, user_hint: str = "") -> dict:
    """Run CNN detection, optionally fusing with a user text hint via LLM."""
    predictor = _get_predictor()
    predictions = predictor.predict(image_path, top_k=top_k)

    confident = [p for p in predictions if p["confidence"] >= min_confidence]
    if not confident:
        raise ValueError(
            f"No food detected above {min_confidence}% confidence. "
            f"Top prediction was: {predictions[0]['food']} at {predictions[0]['confidence']}%"
        )

    top = confident[0]
    resolved = resolve_food_name(top["food"], user_hint) if user_hint.strip() else top["food"]

    return {
        "food": resolved,
        "cnn_food": top["food"],
        "confidence": top["confidence"],
        "all_predictions": predictions,
        "low_confidence": top["confidence"] < 80.0,
        "hint_used": bool(user_hint.strip()),
    }


def log_food_manual(
    food_name: str,
    meal_type: str = "meal",
    goal: str = "general",
    profile_id: str | None = None,
) -> dict:
    """Nutrition lookup + logging for a known food name (used after manual correction)."""
    meal_text = f"I had a typical serving of {food_name}"
    entry = log_meal(meal_text, meal_type, profile_id=profile_id)

    summary = get_daily_summary(profile_id=profile_id)
    recommendations = generate_daily_recommendation(summary["totals"], goal=goal)

    return {
        "meal": entry,
        "daily_summary": summary,
        "recommendations": recommendations,
    }


def analyze_image_and_log(
    image_path: str,
    meal_type: str = "meal",
    top_k: int = 3,
    min_confidence: float = 10.0,
    goal: str = "general",
    profile_id: str | None = None,
) -> dict:
    """Full pipeline: image -> CNN detection -> nutrition lookup -> log."""
    cv = predict_food(image_path, top_k=top_k, min_confidence=min_confidence)
    result = log_food_manual(cv["food"], meal_type=meal_type, goal=goal, profile_id=profile_id)

    return {
        "cv_prediction": cv,
        "meal": result["meal"],
        "daily_summary": result["daily_summary"],
        "recommendations": result["recommendations"],
    }
