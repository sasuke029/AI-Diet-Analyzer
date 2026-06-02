_DEFAULT_TARGETS = {
    "muscle_gain": {"calories": 2800, "protein": 150, "carbs": 300, "fat": 80},
    "weight_loss":  {"calories": 1800, "protein": 120, "carbs": 150, "fat": 60},
    "general":      {"calories": 2200, "protein": 100, "carbs": 250, "fat": 70},
}


def generate_recommendation(nutrition: dict, goal: str = "general") -> list[str]:
    """Per-meal recommendations based on a single food item's nutrition."""
    calories = nutrition["calories"] or 0
    protein  = nutrition["protein"]  or 0
    carbs    = nutrition["carbs"]    or 0
    fat      = nutrition["fat"]      or 0

    recs = []

    if fat > 15:
        recs.append("⚠️ High fat content")
    if carbs > 30:
        recs.append("⚠️ High carbohydrate content")
    if protein < 10:
        recs.append("⚠️ Low protein")

    if goal == "muscle_gain":
        if protein < 20:
            recs.append("💡 Add a protein source (chicken, eggs, legumes) to this meal")
    elif goal == "weight_loss":
        if calories > 300:
            recs.append("💡 Consider a smaller portion to stay within your calorie target")
    else:
        recs.append("💡 Aim for a balanced plate: protein + complex carbs + vegetables")

    return recs


def generate_daily_recommendation(
    daily_totals: dict,
    goal: str = "general",
    targets: dict | None = None
) -> list[str]:
    """Daily-level recommendations comparing accumulated nutrition against targets.

    Args:
        daily_totals: {"calories": X, "protein": Y, "carbs": Z, "fat": W}
        goal: "muscle_gain" | "weight_loss" | "general"
        targets: optional custom daily targets (same keys as daily_totals)
    """
    t = targets or _DEFAULT_TARGETS.get(goal, _DEFAULT_TARGETS["general"])

    cal  = daily_totals.get("calories", 0) or 0
    prot = daily_totals.get("protein",  0) or 0
    carb = daily_totals.get("carbs",    0) or 0
    fat  = daily_totals.get("fat",      0) or 0

    recs = []

    # Calorie balance
    cal_diff = cal - t["calories"]
    if cal_diff > 200:
        recs.append(f"⚠️ Over daily calorie target by {cal_diff:.0f} kcal")
    elif cal_diff < -400:
        recs.append(f"💡 Under daily calorie target by {abs(cal_diff):.0f} kcal — consider an extra meal or snack")

    # Protein
    prot_gap = t["protein"] - prot
    if prot_gap > 20:
        recs.append(f"💡 Protein is {prot_gap:.0f}g below target — add eggs, Greek yogurt, or lean meat")
    elif prot >= t["protein"]:
        recs.append("✅ Great job hitting your daily protein target!")

    # Carbs
    if carb > t["carbs"] * 1.2:
        recs.append(f"⚠️ Carb intake is {carb - t['carbs']:.0f}g above target — reduce refined carbs")

    # Fat
    if fat > t["fat"] * 1.2:
        recs.append(f"⚠️ Fat intake is {fat - t['fat']:.0f}g above target — opt for leaner options")

    # Goal-specific bonus tips
    if goal == "muscle_gain":
        if prot < t["protein"] * 0.8:
            recs.append("💡 Aim for protein with every meal to support muscle synthesis")
    elif goal == "weight_loss":
        if cal <= t["calories"]:
            recs.append("✅ You're within your calorie budget — keep it up!")

    if not recs:
        recs.append("✅ Excellent day — your nutrition is well-balanced!")

    return recs
