from src.nlp.meal_logger import log_meal, get_daily_summary
from src.recommendation.recommendation_engine import generate_daily_recommendation

# Log a sample breakfast
print("Logging breakfast...")
entry = log_meal("I had 2 scrambled eggs, a bowl of oatmeal, and a glass of orange juice", "breakfast")

print(f"\nMeal logged: {entry['meal_type']}")
for food in entry["foods"]:
    n = food["nutrition"]
    print(f"  {food['food']} ({food['estimated_grams']}g) — {n['calories']} kcal | "
          f"P:{n['protein']}g C:{n['carbs']}g F:{n['fat']}g")

print(f"\nMeal totals:")
t = entry["total"]
print(f"  Calories: {t['calories']} | Protein: {t['protein']}g | "
      f"Carbs: {t['carbs']}g | Fat: {t['fat']}g")

# Get daily summary and recommendations
print("\nDaily summary:")
summary = get_daily_summary()
dt = summary["totals"]
print(f"  Total — Cal: {dt['calories']} | P: {dt['protein']}g | "
      f"C: {dt['carbs']}g | F: {dt['fat']}g")

print("\nRecommendations (muscle gain goal):")
recs = generate_daily_recommendation(dt, goal="muscle_gain")
for r in recs:
    print(f"  {r}")
