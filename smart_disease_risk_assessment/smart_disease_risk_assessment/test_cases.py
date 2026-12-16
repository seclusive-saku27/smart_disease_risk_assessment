"""
test_cases.py
-------------
Simple self-checking tests. Run with:   python test_cases.py

No testing library is needed. Each check prints PASS or FAIL.
The tests use their own database file (data/test_health_records.db),
which is deleted before and after the tests, so your real data is never touched.
"""

import os

import assessment
import database
import sample_data
import validation

passed = 0
failed = 0


def check(description, condition):
    """Print PASS or FAIL for one test and keep count."""
    global passed, failed
    if condition:
        passed = passed + 1
        print("PASS: " + description)
    else:
        failed = failed + 1
        print("FAIL: " + description)


def remove_test_database():
    if os.path.exists(database.DB_FILE):
        os.remove(database.DB_FILE)


def test_validation():
    print("\n--- Validation tests ---")
    check("valid whole number is accepted", validation.validate_number("45", 0, 120, True) == (True, 45))
    check("decimal is accepted for temperature", validation.validate_number("36.8", 30, 45, False) == (True, 36.8))
    check("empty text is rejected", validation.validate_number("", 0, 120, True)[0] is False)
    check("spaces only is rejected", validation.validate_number("   ", 0, 120, True)[0] is False)
    check("letters are rejected", validation.validate_number("abc", 0, 120, True)[0] is False)
    check("decimal is rejected when a whole number is needed", validation.validate_number("45.5", 0, 120, True)[0] is False)
    check("negative age is rejected", validation.validate_number("-5", 0, 120, True)[0] is False)
    check("age above 120 is rejected", validation.validate_number("150", 0, 120, True)[0] is False)
    check("'nan' is rejected", validation.validate_number("nan", 30, 45, False)[0] is False)
    check("'inf' is rejected", validation.validate_number("inf", 30, 45, False)[0] is False)
    check("record ID is converted to upper case", validation.validate_record_id("p001") == (True, "P001"))
    check("record ID with a space is rejected", validation.validate_record_id("P 01")[0] is False)
    check("record ID that is too short is rejected", validation.validate_record_id("P")[0] is False)
    check("empty record ID is rejected", validation.validate_record_id("")[0] is False)
    check("normal name is accepted", validation.validate_name("  Aarav   Sharma ") == (True, "Aarav Sharma"))
    check("name with digits is rejected", validation.validate_name("Aarav123")[0] is False)
    check("empty name is rejected", validation.validate_name("")[0] is False)
    check("yes is accepted", validation.validate_yes_no("Yes") == (True, 1))
    check("n is accepted", validation.validate_yes_no("n") == (True, 0))
    check("maybe is rejected", validation.validate_yes_no("maybe")[0] is False)
    check("systolic lower than diastolic is rejected", validation.validate_blood_pressure(70, 90)[0] is False)
    check("normal blood pressure pair is accepted", validation.validate_blood_pressure(120, 80)[0] is True)


def test_assessment():
    print("\n--- Assessment logic tests ---")
    low = sample_data.make_data(30, 36.6, 110, 70, 85)
    check("low example: diabetes level is Low", assessment.assess_diabetes(low)["level"] == "Low")
    check("low example: hypertension level is Low", assessment.assess_hypertension(low)["level"] == "Low")

    high = sample_data.make_data(61, 37.2, 162, 100, 215,
                                 ["excessive_thirst", "frequent_urination", "fatigue", "dizziness"])
    check("high example: diabetes level is High", assessment.assess_diabetes(high)["level"] == "High")
    check("high example: hypertension level is High", assessment.assess_hypertension(high)["level"] == "High")

    only_symptoms = sample_data.make_data(30, 36.6, 110, 70, 85,
                                          ["fatigue", "excessive_thirst", "frequent_urination", "headache", "dizziness"])
    check("symptoms alone cannot reach High (diabetes)", assessment.assess_diabetes(only_symptoms)["level"] != "High")
    check("symptoms alone cannot reach High (hypertension)", assessment.assess_hypertension(only_symptoms)["level"] != "High")

    middle = sample_data.make_data(52, 37.0, 136, 86, 118)
    check("middle example: hypertension level is Moderate", assessment.assess_hypertension(middle)["level"] == "Moderate")
    check("score 0 -> Low", assessment.score_to_level(0) == "Low")
    check("score 2 -> Moderate", assessment.score_to_level(2) == "Moderate")
    check("score 4 -> High", assessment.score_to_level(4) == "High")
    check("temperature note for 38.2 mentions 'Above'", "Above" in assessment.temperature_note(38.2))
    check("disclaimer says it is not a diagnosis", "NOT a medical diagnosis" in assessment.DISCLAIMER)


def test_database():
    print("\n--- Database tests ---")
    database.create_tables()
    database.create_tables()  # running twice must not cause an error
    check("tables can be created twice without error", True)
    check("empty database has 0 patients", database.count_patients() == 0)

    patients_added, assessments_added = sample_data.load_sample_data()
    check("sample data adds 8 patients", patients_added == 8)
    check("sample data adds 11 assessments", assessments_added == 11)
    again_patients, again_assessments = sample_data.load_sample_data()
    check("loading sample data twice adds nothing", again_patients == 0 and again_assessments == 0)

    check("get_all_assessments returns 11 rows", len(database.get_all_assessments()) == 11)
    check("find_patient finds P003", database.find_patient("P003")["full_name"] == "Rahul Verma")
    check("find_patient returns None for unknown ID", database.find_patient("ZZZ9") is None)
    check("search by record ID P002 returns 2 rows", len(database.search_by_record_id("P002")) == 2)
    check("search by name 'sharma' (any case) returns 2 rows", len(database.search_by_name("sharma")) == 2)
    check("search by name with no match returns 0 rows", len(database.search_by_name("Nobody")) == 0)

    history = database.get_patient_history("P001")
    check("history has 2 rows for P001", len(history) == 2)
    check("history is oldest first", history[0]["assessment_date"] < history[1]["assessment_date"])

    # A SQL injection style text must be treated as plain text, not as SQL.
    check("injection-style search text is harmless", len(database.search_by_name("x'; DROP TABLE patients; --")) == 0)
    check("patients table still exists after that search", database.count_patients() == 8)

    # INSERT through save_assessment
    patient_id = database.add_patient("T001", "Test Person")
    data = sample_data.make_data(40, 36.7, 125, 80, 110, ["fatigue"])
    diabetes_result, hypertension_result = assessment.run_assessment(data)
    new_id = database.save_assessment(patient_id, "2026-10-22", data,
                                      diabetes_result["level"], hypertension_result["level"])
    saved = database.get_assessment(new_id)
    check("saved assessment can be read back", saved is not None and saved["full_name"] == "Test Person")
    check("saved age is correct", saved["age"] == 40)

    # UPDATE
    data["blood_sugar"] = 230
    diabetes_result, hypertension_result = assessment.run_assessment(data)
    rows = database.update_assessment(new_id, data, diabetes_result["level"], hypertension_result["level"])
    updated = database.get_assessment(new_id)
    check("update changes 1 row", rows == 1)
    check("updated blood sugar is saved", updated["blood_sugar"] == 230)
    check("diabetes level was recalculated", updated["diabetes_level"] == diabetes_result["level"])
    check("update_patient_name works", database.update_patient_name(patient_id, "Renamed Person") == 1)
    check("renamed patient is found", database.get_assessment(new_id)["full_name"] == "Renamed Person")

    # DELETE
    check("delete removes 1 row", database.delete_assessment(new_id) == 1)
    check("deleted assessment is gone", database.get_assessment(new_id) is None)
    check("deleting a missing ID removes 0 rows", database.delete_assessment(new_id) == 0)

    # Summaries
    check("summary: total assessments is 11", database.summary_averages()["total"] == 11)
    diabetes_groups = database.summary_by_diabetes_level()
    total_in_groups = 0
    for row in diabetes_groups:
        total_in_groups = total_in_groups + row["total"]
    check("GROUP BY diabetes totals add up to 11", total_in_groups == 11)
    check("summary per patient is not empty", len(database.summary_assessments_per_patient()) > 0)
    check("most assessments per patient is 2", database.summary_assessments_per_patient()[0]["total"] == 2)
    check("high indicator patients include P003", "P003" in [r["record_id"] for r in database.summary_high_indicator_patients()])
    check("symptom counts: fatigue is a number", database.summary_symptom_counts()["fatigue"] >= 1)

    # The database itself rejects impossible values (CHECK constraint)
    try:
        database.run_change("INSERT INTO assessments (patient_id, assessment_date, age, body_temp_c, systolic_bp, "
                            "diastolic_bp, blood_sugar, diabetes_level, hypertension_level) "
                            "VALUES (1, '2026-01-01', 500, 36.5, 120, 80, 90, 'Low', 'Low')")
        check("database rejects age 500", False)
    except Exception:
        check("database rejects age 500", True)


def run_all_tests():
    remove_test_database()
    test_validation()
    test_assessment()
    test_database()
    remove_test_database()

    print("\n==============================")
    print("Passed: " + str(passed) + "   Failed: " + str(failed))
    if failed == 0:
        print("All tests passed.")
    else:
        print("Some tests failed. Please read the FAIL lines above.")


if __name__ == "__main__":
    # Use a separate database file for testing.
    database.DB_FILE = os.path.join(database.BASE_FOLDER, "data", "test_health_records.db")
    run_all_tests()
