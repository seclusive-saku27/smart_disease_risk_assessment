"""
main.py
-------
Smart Disease Risk Assessment System Using Python and SQL
A simple menu-driven terminal program (Core Python + SQLite only).

EDUCATIONAL DEMONSTRATION ONLY - not a medical diagnosis tool.

Run it with:   python main.py
"""

import datetime
import sqlite3

import assessment
import database
import display
import sample_data
import validation


# ---------------------------------------------------------------------------
# Entering health information
# ---------------------------------------------------------------------------

def enter_health_information(current=None):
    """Ask for all health values and return them in a dictionary.

    If 'current' (an existing record) is given, pressing Enter keeps the old value.
    """
    if current is None:
        current = {}

    data = {}
    data["age"] = validation.ask_number("Age in years (0-120)", 0, 120, True, current.get("age"))
    data["body_temp_c"] = validation.ask_number("Body temperature in Celsius (30-45)", 30, 45, False,
                                                current.get("body_temp_c"))

    # Systolic must be larger than diastolic, so ask again if the pair does not make sense.
    while True:
        systolic = validation.ask_number("Systolic blood pressure, top number (60-260)", 60, 260, True,
                                         current.get("systolic_bp"))
        diastolic = validation.ask_number("Diastolic blood pressure, bottom number (30-160)", 30, 160, True,
                                          current.get("diastolic_bp"))
        ok, message = validation.validate_blood_pressure(systolic, diastolic)
        if ok:
            break
        print("  Invalid input: " + message + " Please enter both values again.")
    data["systolic_bp"] = systolic
    data["diastolic_bp"] = diastolic

    data["blood_sugar"] = validation.ask_number("Blood sugar reading in mg/dL (20-800)", 20, 800, False,
                                                current.get("blood_sugar"))

    print("Symptoms - answer y or n:")
    for name in assessment.SYMPTOM_NAMES:
        label = assessment.SYMPTOM_LABELS[name]
        data[name] = validation.ask_yes_no("  " + label + "?", current.get(name))

    return data


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------

def add_new_assessment():
    """Menu 1: collect data, assess it, show the result and save it."""
    print("\n--- Add a new health assessment ---")
    display.show_disclaimer()

    record_id = validation.ask_record_id()
    patient = database.find_patient(record_id)

    if patient is None:
        full_name = validation.ask_name()
        patient_id = database.add_patient(record_id, full_name)
        print("New patient created.")
    else:
        patient_id = patient["patient_id"]
        full_name = patient["full_name"]
        print("Existing patient found: " + full_name)

    data = enter_health_information()
    diabetes_result, hypertension_result = assessment.run_assessment(data)
    today = datetime.date.today().isoformat()

    assessment_id = database.save_assessment(patient_id, today, data,
                                             diabetes_result["level"], hypertension_result["level"])

    record = dict(data)
    record["record_id"] = record_id
    record["full_name"] = full_name
    record["assessment_date"] = today
    display.show_result(record, diabetes_result, hypertension_result)
    print("Saved successfully as assessment ID " + str(assessment_id) + ".")


def view_all_assessments():
    """Menu 2: show every saved assessment."""
    print("\n--- All saved assessments ---")
    display.show_records_table(database.get_all_assessments())


def view_one_assessment():
    """Menu 3: show one assessment in full detail."""
    print("\n--- View one assessment in detail ---")
    assessment_id = validation.ask_number("Enter assessment ID", 1, 1000000000, True)
    record = database.get_assessment(assessment_id)
    if record is None:
        print("No assessment found with ID " + str(assessment_id) + ".")
        return
    diabetes_result, hypertension_result = assessment.run_assessment(record)
    display.show_result(record, diabetes_result, hypertension_result)


def search_records():
    """Menu 4: search by record ID (exact) or by name (partial match)."""
    print("\n--- Search records ---")
    print("1. Search by record ID")
    print("2. Search by name (part of a name is fine)")
    choice = input("Choose 1 or 2: ").strip()

    if choice == "1":
        record_id = validation.ask_record_id()
        display.show_records_table(database.search_by_record_id(record_id))
    elif choice == "2":
        name_part = input("Enter name or part of a name: ").strip()
        if name_part == "":
            print("Search text cannot be empty.")
            return
        display.show_records_table(database.search_by_name(name_part))
    else:
        print("Invalid choice. Please enter 1 or 2.")


def view_patient_history():
    """Menu 5: show all earlier assessments of one patient, oldest first."""
    print("\n--- Patient assessment history ---")
    record_id = validation.ask_record_id()
    patient = database.find_patient(record_id)
    if patient is None:
        print("No patient found with record ID " + record_id + ".")
        return
    print("History for " + patient["full_name"] + " (oldest first):")
    display.show_records_table(database.get_patient_history(record_id))


def update_existing_assessment():
    """Menu 6: change the values of an assessment; the levels are recalculated."""
    print("\n--- Update an assessment ---")
    assessment_id = validation.ask_number("Enter assessment ID to update", 1, 1000000000, True)
    record = database.get_assessment(assessment_id)
    if record is None:
        print("No assessment found with ID " + str(assessment_id) + ".")
        return

    display.show_records_table([record])
    print("Press Enter to keep the current value shown in [brackets].")

    patient = database.find_patient(record["record_id"])
    new_name = validation.ask_name("Patient full name", record["full_name"])
    data = enter_health_information(record)

    diabetes_result, hypertension_result = assessment.run_assessment(data)
    database.update_patient_name(patient["patient_id"], new_name)
    database.update_assessment(assessment_id, data, diabetes_result["level"], hypertension_result["level"])

    updated = database.get_assessment(assessment_id)
    display.show_result(updated, diabetes_result, hypertension_result)
    print("Assessment " + str(assessment_id) + " updated.")


def delete_existing_assessment():
    """Menu 7: delete one assessment after asking for confirmation."""
    print("\n--- Delete an assessment ---")
    assessment_id = validation.ask_number("Enter assessment ID to delete", 1, 1000000000, True)
    record = database.get_assessment(assessment_id)
    if record is None:
        print("No assessment found with ID " + str(assessment_id) + ".")
        return

    display.show_records_table([record])
    sure = validation.ask_yes_no("Are you sure you want to permanently delete this assessment?")
    if sure == 1:
        rows_deleted = database.delete_assessment(assessment_id)
        print(str(rows_deleted) + " assessment deleted.")
    else:
        print("Delete cancelled. Nothing was changed.")


def show_summaries():
    """Menu 8: summaries made with SQL (COUNT, AVG, SUM, GROUP BY, JOIN, ORDER BY)."""
    print("\n--- Summary reports ---")
    total = database.count_assessments()
    print("Total patients    : " + str(database.count_patients()))
    print("Total assessments : " + str(total))

    if total == 0:
        print("There is no data yet. Add an assessment or load the sample data first.")
        return

    print("")
    display.show_level_summary("Assessments per illustrative DIABETES indicator level:",
                               database.summary_by_diabetes_level())
    print("")
    display.show_level_summary("Assessments per illustrative HYPERTENSION indicator level:",
                               database.summary_by_hypertension_level())

    averages = database.summary_averages()
    print("")
    print("Average values over all assessments:")
    print("   Age              : " + str(averages["avg_age"]))
    print("   Body temperature : " + str(averages["avg_temp"]) + " C")
    print("   Blood pressure   : " + str(averages["avg_systolic"]) + "/" + str(averages["avg_diastolic"]) + " mmHg")
    print("   Blood sugar      : " + str(averages["avg_sugar"]) + " mg/dL")

    symptoms = database.summary_symptom_counts()
    print("")
    print("Number of assessments reporting each symptom:")
    for name in assessment.SYMPTOM_NAMES:
        print("   " + format(assessment.SYMPTOM_LABELS[name], "<20") + str(symptoms[name]))

    print("")
    print("Assessments per patient (most first):")
    for row in database.summary_assessments_per_patient():
        print("   " + format(row["record_id"], "<10") + format(row["full_name"], "<22") + str(row["total"]))

    print("")
    print("Patients with at least one 'High' demonstration level:")
    high_rows = database.summary_high_indicator_patients()
    if len(high_rows) == 0:
        print("   (none)")
    for row in high_rows:
        print("   " + format(row["record_id"], "<10") + row["full_name"])

    print("")
    display.show_disclaimer()


def load_sample_records():
    """Menu 9: add the fictional sample patients."""
    patients_added, assessments_added = sample_data.load_sample_data()
    if patients_added == 0:
        print("Sample patients are already in the database. Nothing was added.")
    else:
        print("Added " + str(patients_added) + " sample patients and "
              + str(assessments_added) + " sample assessments.")


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

def print_menu():
    print("")
    print("=" * 70)
    print(" SMART DISEASE RISK ASSESSMENT SYSTEM (Educational Demonstration)")
    print("=" * 70)
    print(" 1. Add a new health assessment")
    print(" 2. View all saved assessments")
    print(" 3. View one assessment in detail")
    print(" 4. Search records (by ID or name)")
    print(" 5. View a patient's assessment history")
    print(" 6. Update an assessment")
    print(" 7. Delete an assessment")
    print(" 8. Summary reports")
    print(" 9. Load sample data")
    print(" 0. Exit")


def main():
    """Create the database tables, then keep showing the menu until the user exits."""
    try:
        database.create_tables()
    except sqlite3.Error as error:
        print("Could not set up the database: " + str(error))
        return

    print("Welcome! This program is an EDUCATIONAL DEMONSTRATION only.")
    print("It does not diagnose any disease. Please consult a qualified healthcare professional.")

    while True:
        print_menu()
        choice = input("Choose an option (0-9): ").strip()

        try:
            if choice == "1":
                add_new_assessment()
            elif choice == "2":
                view_all_assessments()
            elif choice == "3":
                view_one_assessment()
            elif choice == "4":
                search_records()
            elif choice == "5":
                view_patient_history()
            elif choice == "6":
                update_existing_assessment()
            elif choice == "7":
                delete_existing_assessment()
            elif choice == "8":
                show_summaries()
            elif choice == "9":
                load_sample_records()
            elif choice == "0":
                print("Goodbye! Remember: consult a healthcare professional for real health advice.")
                break
            else:
                print("Invalid choice. Please type a number from 0 to 9.")
        except sqlite3.Error as error:
            # A database problem should not crash the whole program.
            print("Database error: " + str(error))
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C or end of input while inside an option: go back to the menu or stop.
            print("\nInput cancelled.")
            break


# Run main() only when this file is started directly (python main.py).
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")
