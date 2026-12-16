"""
sample_data.py
--------------
Realistic (but completely FICTIONAL) sample patients and assessments for practice.
All names and values are invented for learning purposes.
"""

import assessment
import database


def make_data(age, temp, systolic, diastolic, sugar, symptoms=()):
    """Build a health-data dictionary. 'symptoms' is a list of symptom names."""
    data = {
        "age": age,
        "body_temp_c": temp,
        "systolic_bp": systolic,
        "diastolic_bp": diastolic,
        "blood_sugar": sugar,
    }
    for name in assessment.SYMPTOM_NAMES:
        if name in symptoms:
            data[name] = 1
        else:
            data[name] = 0
    return data


# Each patient has a record ID, a name, and a list of (date, health data) pairs.
SAMPLE_PATIENTS = [
    {"record_id": "P001", "name": "Aarav Sharma", "assessments": [
        ("2026-08-10", make_data(45, 36.8, 118, 76, 92)),
        ("2026-09-15", make_data(45, 36.9, 126, 82, 108, ["fatigue"])),
    ]},
    {"record_id": "P002", "name": "Priya Nair", "assessments": [
        ("2026-07-05", make_data(52, 37.0, 136, 86, 118, ["headache"])),
        ("2026-10-01", make_data(52, 37.1, 148, 94, 135, ["headache", "dizziness", "fatigue"])),
    ]},
    {"record_id": "P003", "name": "Rahul Verma", "assessments": [
        ("2026-06-20", make_data(61, 37.2, 150, 96, 190, ["excessive_thirst"])),
        ("2026-09-28", make_data(61, 37.2, 162, 100, 215, ["excessive_thirst", "frequent_urination", "fatigue", "dizziness"])),
    ]},
    {"record_id": "P004", "name": "Sneha Iyer", "assessments": [
        ("2026-09-02", make_data(29, 36.6, 110, 70, 85)),
    ]},
    {"record_id": "P005", "name": "Mohammed Khan", "assessments": [
        ("2026-10-10", make_data(38, 38.2, 132, 84, 118, ["headache"])),
    ]},
    {"record_id": "P006", "name": "Anita Das", "assessments": [
        ("2026-10-12", make_data(70, 36.5, 185, 122, 160, ["headache", "dizziness", "fatigue"])),
    ]},
    {"record_id": "P007", "name": "Karthik Reddy", "assessments": [
        ("2026-10-15", make_data(34, 36.7, 122, 78, 130, ["excessive_thirst", "frequent_urination"])),
    ]},
    {"record_id": "P008", "name": "Meera Joshi", "assessments": [
        ("2026-10-18", make_data(55, 36.8, 138, 88, 105)),
    ]},
]


def load_sample_data():
    """Add the sample patients to the database.
    A sample patient whose record ID already exists is skipped (so running this
    twice does not create duplicates). Returns (patients_added, assessments_added)."""
    patients_added = 0
    assessments_added = 0

    for patient in SAMPLE_PATIENTS:
        if database.find_patient(patient["record_id"]) is not None:
            continue  # already in the database

        patient_id = database.add_patient(patient["record_id"], patient["name"])
        patients_added = patients_added + 1

        for assessment_date, data in patient["assessments"]:
            diabetes_result, hypertension_result = assessment.run_assessment(data)
            database.save_assessment(patient_id, assessment_date, data,
                                     diabetes_result["level"], hypertension_result["level"])
            assessments_added = assessments_added + 1

    return patients_added, assessments_added
