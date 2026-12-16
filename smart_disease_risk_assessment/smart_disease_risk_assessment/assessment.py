"""
assessment.py
-------------
Very simple, RULE-BASED, EDUCATIONAL risk-indicator logic.

IMPORTANT - PLEASE READ
  * This is a learning demonstration for Python and SQL students.
  * The numbers used below are ILLUSTRATIVE example cut-offs chosen to
    keep the code simple. They are NOT medically validated thresholds.
  * The results are NOT a diagnosis and are NOT a clinical assessment.
  * Symptoms alone cannot identify any disease.
  * For real evaluation, always consult a qualified healthcare professional.
"""

# Names of the symptom fields (they match the database column names).
SYMPTOM_NAMES = ["fatigue", "excessive_thirst", "frequent_urination", "headache", "dizziness"]

# Which symptoms are counted for which demonstration.
DIABETES_SYMPTOMS = ["fatigue", "excessive_thirst", "frequent_urination"]
HYPERTENSION_SYMPTOMS = ["headache", "dizziness"]

# Friendly names used when printing.
SYMPTOM_LABELS = {
    "fatigue": "Fatigue",
    "excessive_thirst": "Excessive thirst",
    "frequent_urination": "Frequent urination",
    "headache": "Headache",
    "dizziness": "Dizziness",
}

DISCLAIMER = (
    "EDUCATIONAL DEMONSTRATION ONLY: These results show illustrative risk\n"
    "indicators from simple example rules. They are NOT validated clinical\n"
    "assessments and NOT a medical diagnosis. Please consult a qualified\n"
    "healthcare professional for any real evaluation or health concern."
)

# One generic, non-diagnostic message for each indicator level.
LEVEL_MESSAGES = {
    "Low": "Few example indicators were noticed by this demo rule set.",
    "Moderate": "Some example indicators were noticed by this demo rule set.",
    "High": "Several example indicators were noticed by this demo rule set.",
}


def score_to_level(score):
    """Turn a points total into a level word: Low, Moderate or High."""
    if score <= 1:
        return "Low"
    elif score <= 3:
        return "Moderate"
    else:
        return "High"


def assess_diabetes(data):
    """Illustrative blood-sugar indicator (mg/dL) plus a few related symptoms.

    data is a dictionary with the keys 'blood_sugar' and the symptom names (0 or 1).
    Returns a dictionary: {"score": number, "level": text, "reasons": list of text}
    """
    reasons = []
    sugar = data["blood_sugar"]

    # Points from the blood sugar reading (example cut-offs, NOT medical rules).
    if sugar < 100:
        sugar_points = 0
        reasons.append("Blood sugar reading is below the example cut-off of 100 mg/dL (0 points).")
    elif sugar < 126:
        sugar_points = 1
        reasons.append("Blood sugar reading is in the example range 100-125 mg/dL (1 point).")
    elif sugar < 200:
        sugar_points = 2
        reasons.append("Blood sugar reading is in the example range 126-199 mg/dL (2 points).")
    else:
        sugar_points = 3
        reasons.append("Blood sugar reading is at or above the example cut-off of 200 mg/dL (3 points).")

    # One point for each related symptom, but never more than 2 points in total,
    # because symptoms alone must not drive the result.
    symptom_points = 0
    for name in DIABETES_SYMPTOMS:
        if data[name] == 1:
            symptom_points = symptom_points + 1
            reasons.append("Symptom reported: " + SYMPTOM_LABELS[name] + " (1 point, max 2 for symptoms).")
    if symptom_points > 2:
        symptom_points = 2

    score = sugar_points + symptom_points
    return {"score": score, "level": score_to_level(score), "reasons": reasons}


def assess_hypertension(data):
    """Illustrative blood-pressure indicator (mmHg) plus headache/dizziness.

    data is a dictionary with 'systolic_bp', 'diastolic_bp' and the symptom names (0 or 1).
    Returns a dictionary: {"score": number, "level": text, "reasons": list of text}
    """
    reasons = []
    top = data["systolic_bp"]
    bottom = data["diastolic_bp"]

    # Points from the blood pressure reading (example cut-offs, NOT medical rules).
    if top >= 180 or bottom >= 120:
        bp_points = 4
        reasons.append("Blood pressure is at or above the example cut-off of 180/120 (4 points).")
    elif top >= 140 or bottom >= 90:
        bp_points = 3
        reasons.append("Blood pressure is at or above the example cut-off of 140/90 (3 points).")
    elif top >= 130 or bottom >= 80:
        bp_points = 2
        reasons.append("Blood pressure is at or above the example cut-off of 130/80 (2 points).")
    elif top >= 120:
        bp_points = 1
        reasons.append("Systolic pressure is at or above the example cut-off of 120 (1 point).")
    else:
        bp_points = 0
        reasons.append("Blood pressure is below the example cut-off of 120/80 (0 points).")

    # At most ONE point for symptoms, no matter how many are reported.
    symptom_points = 0
    for name in HYPERTENSION_SYMPTOMS:
        if data[name] == 1:
            symptom_points = 1
            reasons.append("Symptom reported: " + SYMPTOM_LABELS[name] + " (1 point, max 1 for symptoms).")

    score = bp_points + symptom_points
    return {"score": score, "level": score_to_level(score), "reasons": reasons}


def temperature_note(temp_c):
    """A short information note about body temperature (degrees Celsius).
    It is only a note and is NOT used in the diabetes or hypertension levels."""
    if temp_c < 35.0:
        return "Below the example typical range (35.0-37.5 C)."
    elif temp_c <= 37.5:
        return "Within the example typical range (35.0-37.5 C)."
    else:
        return "Above the example typical range (35.0-37.5 C)."


def run_assessment(data):
    """Run both demonstrations and return (diabetes_result, hypertension_result)."""
    diabetes_result = assess_diabetes(data)
    hypertension_result = assess_hypertension(data)
    return diabetes_result, hypertension_result
