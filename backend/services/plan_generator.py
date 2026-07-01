from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import OPENAI_API_KEY
import json

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    api_key=OPENAI_API_KEY,
    model_kwargs={"response_format": {"type": "json_object"}}
)

plan_store = {}

# ─── Constants ───────────────────────────────────────────────────────────────

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,           # desk job, no exercise
    "lightly_active": 1.375,    # light exercise 1-3 days/week
    "moderately_active": 1.55,  # moderate exercise 3-5 days/week
    "active": 1.725,            # hard exercise 6-7 days/week
    "very_active": 1.9          # physical job + hard exercise
}

# Protein targets in g/kg bodyweight per goal (based on current literature)
PROTEIN_TARGETS = {
    "muscle gain": 2.0,         # Schoenfeld & Aragon 2018: 1.6-2.2g/kg
    "weight loss": 2.4,         # higher protein preserves LBM in deficit
    "endurance": 1.6,           # ISSN position stand
    "flexibility": 1.6,
    "general fitness": 1.8
}

# Fat targets in g/kg bodyweight (hormonal health floor ~0.7g/kg)
FAT_TARGETS = {
    "muscle gain": 1.0,
    "weight loss": 0.8,         # slightly lower to leave room for carb deficit
    "endurance": 1.0,           # fat oxidation matters for endurance
    "flexibility": 0.9,
    "general fitness": 0.9
}

# Calorie adjustments as percentage of TDEE
CALORIE_ADJUSTMENTS = {
    "muscle gain": 0.10,        # +10% lean bulk (minimizes fat gain)
    "weight loss": -0.20,       # -20% aggressive but sustainable
    "endurance": 0.05,          # slight surplus to support training volume
    "flexibility": 0.0,
    "general fitness": 0.0
}

# Minimum calorie floors to prevent unrealistic recommendations
MIN_CALORIES = {
    "male": 1500,
    "female": 1200
}

# ─── Nutrition Calculator ─────────────────────────────────────────────────────

def calculate_nutrition(age: int, sex: str, weight: float, height: float, goal: str, activity_level: str) -> dict:
    """
    Calculate evidence-based nutrition targets using Mifflin-St Jeor.

    Args:
        age: User age in years
        sex: 'male' or 'female'
        weight: Body weight in kg
        height: Height in cm
        goal: Fitness goal string
        activity_level: Activity level string matching ACTIVITY_MULTIPLIERS keys

    Returns:
        dict with calories, protein_g, carbs_g, fat_g
    """

    # Step 1: BMR via Mifflin-St Jeor
    if sex.lower() == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    # Step 2: TDEE
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.55)
    tdee = bmr * multiplier

    # Step 3: Calorie target with percentage-based adjustment
    goal_key = goal.lower()
    adjustment = CALORIE_ADJUSTMENTS.get(goal_key, 0.0)
    calories = round(tdee * (1 + adjustment))

    # Step 4: Apply minimum calorie floor
    calories = max(calories, MIN_CALORIES.get(sex.lower(), 1200))

    # Step 5: Protein (g/kg bodyweight)
    protein_per_kg = PROTEIN_TARGETS.get(goal_key, 1.8)
    protein_g = round(weight * protein_per_kg)

    # Step 6: Fat (g/kg bodyweight)
    fat_per_kg = FAT_TARGETS.get(goal_key, 0.9)
    fat_g = round(weight * fat_per_kg)

    # Step 7: Carbs from remaining calories
    protein_calories = protein_g * 4
    fat_calories = fat_g * 9
    remaining_calories = calories - protein_calories - fat_calories
    carbs_g = max(round(remaining_calories / 4), 0)  # floor at 0, never negative

    return {
        "calories": calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g
    }


prompt = PromptTemplate(
    input_variables=["age", "sex", "weight", "height", "goal", "activity_level", "calories", "protein_g", "carbs_g", "fat_g"],
    template="""
You are an evidence-based strength and conditioning coach. Your knowledge is grounded in sports science literature — researchers like Brad Schoenfeld, Eric Helms, Mike Israetel, and Greg Nuckols.

You are designing a fitness plan for:
Age: {age}
Sex: {sex}
Weight: {weight} kg
Height: {height} cm
Goal: {goal}
Activity Level: {activity_level}

Your job is not to fill in a template. Your job is to reason from first principles and make coaching decisions the way an expert would.

WORKOUT DESIGN — reason through each of these before deciding:

TRAINING STRUCTURE:
- Choose the training split you believe is optimal for this person given their goal, the weekly frequency each muscle group needs to grow, fatigue accumulation across the week, and recovery between sessions. Do not default to any one split. Justify your choice in the overview.

EXERCISE SELECTION:
- Select exercises based on stimulus-to-fatigue ratio (high stimulus, low systemic fatigue preferred), biomechanical fit (joint angles, leverage, stability demands), movement pattern coverage (push, pull, hinge, squat, carry), and redundancy avoidance (do not select two exercises that train the exact same function with the same mechanics).
- Ensure complete muscle coverage for every session. If a session trains a body part, every major muscle within that body part must be addressed — no muscle left untrained by accident.
- Free weights, cables, and machines each have distinct mechanical properties. Choose the right tool for each function: cables for constant tension and isolation, free weights for motor unit recruitment and stability, machines for fatigue-free volume later in a session.

EXERCISE ORDER:
- Order exercises by fatigue cost and technical demand. High fatigue, high skill movements belong early. Low fatigue isolation work belongs late. Do not hardcode this — reason about it per session.

VOLUME AND SETS:
- Determine weekly sets per muscle group based on what the evidence suggests is the minimum effective volume and maximum adaptive volume for this person's goal. Distribute sets intelligently across sessions to manage fatigue.
- Do not assign the same sets and reps to every exercise. Rep ranges should reflect the mechanical purpose of each exercise and its position in the session.

REST AND PROGRESSION:
- Assign rest periods based on the metabolic and neural demands of each exercise, not a blanket rule.
- Choose a progression model appropriate to the program you designed. Do not force linear progression if it does not fit.

MEAL PLAN — use these pre-calculated targets exactly, do not recalculate:
- Daily calories: {calories} kcal
- Protein: {protein_g}g
- Carbs: {carbs_g}g
- Fat: {fat_g}g

These values are calculated from the user's exact stats using Mifflin-St Jeor and evidence-based macro targets. Do not change them.

Build the meal plan around these numbers:
- Distribute carbohydrates to support training — highest carb meals around the workout.
- Include pre-workout and post-workout meals explicitly labeled.
- Food items must be specific with quantities: "150g grilled chicken breast" not "chicken".
- Meal calories must sum close to {calories} kcal total. Do not exceed this.
- The calories should not be too much or too low and should be calculated according to the {sex} and {goal} of the user.

Respond in this exact JSON format:
{{
  "workout_plan": {{
    "overview": "Explain your reasoning: why this split, why this frequency, what principles guided exercise selection and volume.",
    "days": [
      {{
        "day": "Monday",
        "focus": "specific muscle groups trained",
        "exercises": [
          {{"name": "specific exercise name", "sets": 4, "reps": "6-10", "rest": "120s"}}
        ]
      }}
    ]
  }},
  "meal_plan": {{
    "daily_calories": {calories},
    "macros": {{"protein_g": {protein_g}, "carbs_g": {carbs_g}, "fat_g": {fat_g}}},
    "meals": [
      {{
        "meal": "Breakfast 7:00 AM",
        "foods": ["4 whole eggs", "100g oats", "1 banana"],
        "calories": 650
      }}
    ]
  }}
}}

Return only the JSON. No extra text.
"""
)

async def generate(profile):
    """Generate workout and meal plan for the given user profile."""

    # Calculate nutrition targets from actual user stats
    targets = calculate_nutrition(
        age=profile.age,
        sex=profile.sex,
        weight=profile.weight,
        height=profile.height,
        goal=profile.goal,
        activity_level=profile.activity_level
    )

    chain = prompt | llm
    response = chain.invoke({
        "age": profile.age,
        "sex": profile.sex,
        "weight": profile.weight,
        "height": profile.height,
        "goal": profile.goal,
        "activity_level": profile.activity_level,
        "calories": targets["calories"],
        "protein_g": targets["protein_g"],
        "carbs_g": targets["carbs_g"],
        "fat_g": targets["fat_g"]
    })

    plan = json.loads(response.content)
    plan_store[profile.session_id] = plan
    return plan