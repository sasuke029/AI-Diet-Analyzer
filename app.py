import sys
sys.stdout.reconfigure(encoding="utf-8")

import tempfile
import os
from pathlib import Path

import streamlit as st

from src.utils.profile_manager import (
    list_profiles,
    get_profile,
    create_profile,
    update_profile,
    delete_profile,
    calculate_targets,
    DEFAULT_TARGETS,
)

st.set_page_config(
    page_title="AI Diet Analyzer",
    page_icon="🥗",
    layout="centered",
)

# ── Session state defaults ────────────────────────────────────────────────────
if "active_profile_id" not in st.session_state:
    st.session_state.active_profile_id = None
if "show_create_profile" not in st.session_state:
    st.session_state.show_create_profile = False
if "show_edit_targets" not in st.session_state:
    st.session_state.show_edit_targets = False
if "cv_result" not in st.session_state:
    st.session_state.cv_result = None
if "last_uploaded_name" not in st.session_state:
    st.session_state.last_uploaded_name = None


# ── Helpers ───────────────────────────────────────────────────────────────────
GOAL_LABELS = {
    "muscle_gain": "💪 Muscle Gain",
    "weight_loss":  "🔥 Weight Loss",
    "general":      "⚖️ General Health",
}
ACTIVITY_LABELS = {
    "sedentary":   "Sedentary (desk job, no exercise)",
    "light":       "Light (1-3 days/week exercise)",
    "moderate":    "Moderate (3-5 days/week)",
    "active":      "Active (6-7 days/week)",
    "very_active": "Very Active (athlete / physical job)",
}


def profile_display_name(pid, p):
    return f"{p['name']} — {GOAL_LABELS.get(p['goal'], p['goal'])}"


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.title("👤 Profiles")

    profiles = list_profiles()

    if not profiles:
        st.info("No profiles yet. Create one to get started.")
        st.session_state.show_create_profile = True
    else:
        options = {pid: profile_display_name(pid, p) for pid, p in profiles.items()}
        options["__new__"] = "➕ Create new profile"

        current = st.session_state.active_profile_id
        if current not in options:
            current = next(iter(profiles))
            st.session_state.active_profile_id = current

        selected = st.selectbox(
            "Active profile",
            options=list(options.keys()),
            format_func=lambda x: options[x],
            index=list(options.keys()).index(current),
            key="profile_selector",
        )

        if selected == "__new__":
            st.session_state.show_create_profile = True
        else:
            if selected != st.session_state.active_profile_id:
                st.session_state.active_profile_id = selected
                st.session_state.show_create_profile = False
                st.session_state.show_edit_targets = False
                st.rerun()

    # ── Active profile details ────────────────────────────────────────────────
    if st.session_state.active_profile_id and not st.session_state.show_create_profile:
        pid = st.session_state.active_profile_id
        profile = get_profile(pid)

        if profile:
            st.divider()
            st.subheader(profile["name"])

            col1, col2 = st.columns(2)
            with col1:
                st.caption("Goal")
                st.write(GOAL_LABELS.get(profile["goal"], profile["goal"]))
            with col2:
                if profile.get("weight_kg"):
                    st.caption("Weight")
                    st.write(f"{profile['weight_kg']} kg")

            st.divider()
            st.caption("Daily Targets")

            t = profile["targets"]
            st.write(f"Calories: **{t['calories']} kcal**")
            st.write(f"Protein:  **{t['protein']} g**")
            st.write(f"Carbs:    **{t['carbs']} g**")
            st.write(f"Fat:      **{t['fat']} g**")

            if st.button("✏️ Edit Targets", use_container_width=True):
                st.session_state.show_edit_targets = not st.session_state.show_edit_targets

            if st.session_state.show_edit_targets:
                with st.form("edit_targets_form"):
                    st.write("**Update daily targets**")
                    new_cal  = st.number_input("Calories (kcal)", value=int(t["calories"]), min_value=800,  max_value=6000, step=50)
                    new_prot = st.number_input("Protein (g)",     value=int(t["protein"]),  min_value=10,   max_value=400,  step=5)
                    new_carb = st.number_input("Carbs (g)",       value=int(t["carbs"]),    min_value=10,   max_value=800,  step=5)
                    new_fat  = st.number_input("Fat (g)",         value=int(t["fat"]),      min_value=10,   max_value=300,  step=5)
                    if st.form_submit_button("Save", use_container_width=True):
                        update_profile(pid, {"targets": {
                            "calories": new_cal, "protein": new_prot,
                            "carbs": new_carb, "fat": new_fat,
                        }})
                        st.session_state.show_edit_targets = False
                        st.success("Targets updated!")
                        st.rerun()

            st.divider()
            if st.button("🗑️ Delete Profile", use_container_width=True, type="secondary"):
                delete_profile(pid)
                st.session_state.active_profile_id = None
                st.rerun()

    # ── Meal type (only when profile active) ─────────────────────────────────
    if st.session_state.active_profile_id and not st.session_state.show_create_profile:
        st.divider()
        st.subheader("Meal Type")
        meal_type = st.selectbox(
            "When are you eating?",
            options=["breakfast", "lunch", "dinner", "snack"],
            index=1,
        )
    else:
        meal_type = "meal"


# ═══════════════════════════════════════════════════════════════════════════════
# CREATE PROFILE FORM
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state.show_create_profile:
    st.title("Create Profile")

    with st.form("create_profile_form"):
        name = st.text_input("Your name *", placeholder="e.g. Alex")

        col1, col2 = st.columns(2)
        with col1:
            gender = st.selectbox("Gender", ["male", "female"])
            age    = st.number_input("Age", min_value=10, max_value=100, value=25)
        with col2:
            weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=70.0, step=0.5)
            height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=170.0, step=0.5)

        activity = st.selectbox(
            "Activity level",
            options=list(ACTIVITY_LABELS.keys()),
            format_func=lambda x: ACTIVITY_LABELS[x],
            index=2,
        )

        goal = st.selectbox(
            "Fitness goal",
            options=list(GOAL_LABELS.keys()),
            format_func=lambda x: GOAL_LABELS[x],
        )

        # Auto-calculate targets preview
        auto = calculate_targets(age, weight, height, gender, activity, goal)
        st.divider()
        st.write("**Auto-calculated daily targets** (you can adjust these):")
        col1, col2, col3, col4 = st.columns(4)
        t_cal  = col1.number_input("Calories", value=auto["calories"], min_value=800,  max_value=6000, step=50)
        t_prot = col2.number_input("Protein g", value=auto["protein"],  min_value=10,   max_value=400,  step=5)
        t_carb = col3.number_input("Carbs g",   value=auto["carbs"],    min_value=10,   max_value=800,  step=5)
        t_fat  = col4.number_input("Fat g",     value=auto["fat"],      min_value=10,   max_value=300,  step=5)

        submitted = st.form_submit_button("Create Profile", type="primary", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Name is required.")
        else:
            pid = create_profile(
                name=name.strip(),
                goal=goal,
                targets={"calories": t_cal, "protein": t_prot, "carbs": t_carb, "fat": t_fat},
                age=age, weight_kg=weight, height_cm=height,
                gender=gender, activity_level=activity,
            )
            st.session_state.active_profile_id = pid
            st.session_state.show_create_profile = False
            st.success(f"Profile '{name}' created!")
            st.rerun()

    st.stop()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN — ANALYZE PAGE
# ═══════════════════════════════════════════════════════════════════════════════
if not st.session_state.active_profile_id:
    st.title("🥗 AI Diet Analyzer")
    st.info("Create a profile from the sidebar to get started.")
    st.stop()

pid     = st.session_state.active_profile_id
profile = get_profile(pid)
targets = profile["targets"]
goal    = profile["goal"]

st.title("🥗 AI Diet Analyzer")
st.caption(f"Logged in as **{profile['name']}** · {GOAL_LABELS.get(goal, goal)}")

# ── Today's meal history (always visible at top) ──────────────────────────────
from src.nlp.meal_logger import get_daily_summary as _get_summary
_today = _get_summary(profile_id=pid)

if _today["meals"]:
    with st.expander(f"📋 Today's meals ({len(_today['meals'])} logged)", expanded=False):
        for i, m in enumerate(_today["meals"], 1):
            time_str = m["timestamp"][11:16]  # HH:MM
            foods_str = ", ".join(f["food"].title() for f in m["foods"])
            mt = m["meal_type"].title()
            t  = m["total"]
            st.markdown(
                f"**{i}. {mt}** · {time_str} — {foods_str}  \n"
                f"Cal: **{t['calories']}** kcal | P: **{t['protein']}g** | C: **{t['carbs']}g** | F: **{t['fat']}g**"
            )
            if i < len(_today["meals"]):
                st.divider()

    dt = _today["totals"]
    st.caption(
        f"Running daily total — "
        f"Cal: **{dt['calories']}** / {targets['calories']} kcal · "
        f"P: **{dt['protein']}g** / {targets['protein']}g · "
        f"C: **{dt['carbs']}g** / {targets['carbs']}g · "
        f"F: **{dt['fat']}g** / {targets['fat']}g"
    )
    st.divider()
else:
    st.caption("No meals logged today yet.")
    st.divider()

uploaded = st.file_uploader(
    "Drop your food photo here",
    type=["jpg", "jpeg", "png", "webp"],
    help="Works best with clear, single-dish photos",
)

# Reset CV result when a new image is uploaded
if uploaded and uploaded.name != st.session_state.last_uploaded_name:
    st.session_state.cv_result = None
    st.session_state.last_uploaded_name = uploaded.name

if uploaded:
    st.image(uploaded, caption="Your food", use_container_width=True)

    user_hint = st.text_input(
        "Describe the food (optional — helps the model)",
        placeholder="e.g. 'bowl of mixed nuts with cashews and almonds', 'grilled chicken with rice'",
    )

    # ── STEP 1: Detect ────────────────────────────────────────────────────
    if st.session_state.cv_result is None:
        if st.button("Detect Food", type="primary", use_container_width=True):
            with st.spinner("Detecting food..." + (" + asking LLM..." if user_hint.strip() else "")):
                suffix = Path(uploaded.name).suffix or ".jpg"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded.read())
                    tmp_path = tmp.name
                try:
                    from src.pipeline.unified_pipeline import predict_food
                    st.session_state.cv_result = predict_food(tmp_path, top_k=3, min_confidence=10.0, user_hint=user_hint)
                except Exception as e:
                    st.error(f"Detection failed: {e}")
                finally:
                    try:
                        os.unlink(tmp_path)
                    except Exception:
                        pass
            st.rerun()

    # ── STEP 2: Confirm / correct, then log ───────────────────────────────
    if st.session_state.cv_result is not None:
        cv = st.session_state.cv_result

        cnn_label = cv["cnn_food"].replace("_", " ").title()
        resolved_label = cv["food"].replace("_", " ").title()

        if cv["hint_used"] and cv["food"] != cv["cnn_food"]:
            st.info(f"CNN predicted **{cnn_label}** ({cv['confidence']}%) → LLM resolved to **{resolved_label}** based on your description.")
        elif cv["low_confidence"]:
            st.warning(f"Low confidence ({cv['confidence']}%) — CNN predicted **{cnn_label}**. Please verify or correct below.")
        else:
            st.success(f"Detected: **{resolved_label}** ({cv['confidence']}% confidence)")

        with st.expander("All CNN predictions"):
            for p in cv["all_predictions"]:
                st.write(f"{p['food'].replace('_', ' ').title()}: {p['confidence']}%")

        st.divider()

        food_name = st.text_input(
            "Food name (correct if still wrong)",
            value=cv["food"].replace("_", " "),
            help="Type the actual food if still incorrect, e.g. 'mixed nuts', 'cashews', 'banana'",
        )

        col_log, col_reset = st.columns([3, 1])
        log_clicked   = col_log.button("Log & Get Nutrition", type="primary", use_container_width=True)
        reset_clicked = col_reset.button("↩ Re-detect", use_container_width=True)

        if reset_clicked:
            st.session_state.cv_result = None
            st.rerun()

        if log_clicked:
            with st.spinner("Looking up nutrition and logging meal..."):
                try:
                    from src.pipeline.unified_pipeline import log_food_manual
                    result = log_food_manual(
                        food_name=food_name.strip(),
                        meal_type=meal_type,
                        goal=goal,
                        profile_id=pid,
                    )
                except Exception as e:
                    st.error(f"Logging failed: {e}")
                    st.stop()

            st.session_state.cv_result = None  # ready for next photo

            # ── Meal nutrition ─────────────────────────────────────────────
            st.subheader(f"Meal Nutrition ({meal_type.title()})")
            meal  = result["meal"]
            total = meal["total"]

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Calories", f"{total['calories']} kcal")
            col2.metric("Protein",  f"{total['protein']} g")
            col3.metric("Carbs",    f"{total['carbs']} g")
            col4.metric("Fat",      f"{total['fat']} g")

            with st.expander("Per-food breakdown"):
                for food in meal["foods"]:
                    n    = food["nutrition"]
                    cal  = n["calories"] if n["calories"] is not None else "N/A"
                    prot = n["protein"]  if n["protein"]  is not None else "N/A"
                    carb = n["carbs"]    if n["carbs"]    is not None else "N/A"
                    fat  = n["fat"]      if n["fat"]      is not None else "N/A"
                    st.write(
                        f"**{food['food'].title()}** ({food['estimated_grams']}g) — "
                        f"Cal: {cal} | P: {prot}g | C: {carb}g | F: {fat}g"
                    )

            st.divider()

            # ── Daily summary vs targets ───────────────────────────────────
            st.subheader("Today's Totals vs Your Targets")
            dt = result["daily_summary"]["totals"]

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Calories", f"{dt['calories']} kcal", delta=f"{dt['calories'] - targets['calories']:.0f} kcal", delta_color="inverse")
            col2.metric("Protein",  f"{dt['protein']} g",     delta=f"{dt['protein']  - targets['protein']:.0f} g")
            col3.metric("Carbs",    f"{dt['carbs']} g",       delta=f"{dt['carbs']    - targets['carbs']:.0f} g",       delta_color="inverse")
            col4.metric("Fat",      f"{dt['fat']} g",         delta=f"{dt['fat']      - targets['fat']:.0f} g",         delta_color="inverse")

            for label, key, unit in [("Calories", "calories", "kcal"), ("Protein", "protein", "g"), ("Carbs", "carbs", "g"), ("Fat", "fat", "g")]:
                pct = min(dt[key] / targets[key], 1.0) if targets[key] else 0
                st.write(f"{label}: {dt[key]}{unit} / {targets[key]}{unit}")
                st.progress(pct)

            st.divider()

            # ── Recommendations ───────────────────────────────────────────
            st.subheader("Recommendations")
            for rec in result["recommendations"]:
                st.write(rec)
