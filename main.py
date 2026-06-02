import sys
sys.stdout.reconfigure(encoding="utf-8")

from src.pipeline.unified_pipeline import analyze_image_and_log

IMAGE_PATH = "data/test_food2.png"
MEAL_TYPE  = "lunch"
GOAL       = "muscle_gain"

print(f"Analyzing image: {IMAGE_PATH}\n")

result = analyze_image_and_log(
    image_path=IMAGE_PATH,
    meal_type=MEAL_TYPE,
    top_k=3,
    min_confidence=10.0,
    goal=GOAL,
)

# --- CNN result ---
cv = result["cv_prediction"]
print(f"CNN detected: {cv['food']} ({cv['confidence']}% confidence)")
print("All predictions:")
for p in cv["all_predictions"]:
    print(f"  {p['food']:<25} {p['confidence']}%")

# --- Meal entry ---
print(f"\nMeal logged as: {result['meal']['meal_type']}")
for food in result["meal"]["foods"]:
    n = food["nutrition"]
    cal  = n["calories"] if n["calories"] is not None else "N/A"
    prot = n["protein"]  if n["protein"]  is not None else "N/A"
    carb = n["carbs"]    if n["carbs"]    is not None else "N/A"
    fat  = n["fat"]      if n["fat"]      is not None else "N/A"
    print(f"  {food['food']} ({food['estimated_grams']}g) — "
          f"Cal:{cal} | P:{prot}g | C:{carb}g | F:{fat}g")

t = result["meal"]["total"]
print(f"\nMeal total — Cal:{t['calories']} | P:{t['protein']}g | "
      f"C:{t['carbs']}g | F:{t['fat']}g")

# --- Daily summary ---
dt = result["daily_summary"]["totals"]
print(f"\nDaily total — Cal:{dt['calories']} | P:{dt['protein']}g | "
      f"C:{dt['carbs']}g | F:{dt['fat']}g")

# --- Recommendations ---
print(f"\nRecommendations (goal: {GOAL}):")
for r in result["recommendations"]:
    print(f"  {r}")
