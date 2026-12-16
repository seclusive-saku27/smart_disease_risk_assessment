"""
display.py
----------
Functions that only PRINT things (no database work, no input).
"""

import assessment


def show_disclaimer():
    """Print the educational disclaimer."""
    print("-" * 70)
    print(assessment.DISCLAIMER)
    print("-" * 70)


def symptoms_text(record):
    """Return the reported symptoms as one line of text."""
    found = []
    for name in assessment.SYMPTOM_NAMES:
        if record[name] == 1:
            found.append(assessment.SYMPTOM_LABELS[name])
    if len(found) == 0:
        return "None reported"
    return ", ".join(found)


def show_result(record, diabetes_result, hypertension_result):
    """Print one assessment in detail, including the reasons for each level."""
    print("")
    print("=" * 70)
    print("ASSESSMENT RESULT (EDUCATIONAL DEMONSTRATION)")
    print("=" * 70)
    print("Patient        : " + record["full_name"] + " (Record ID: " + record["record_id"] + ")")
    print("Date           : " + record["assessment_date"])
    print("Age            : " + str(record["age"]))
    print("Body temp      : " + str(record["body_temp_c"]) + " C  -> " + assessment.temperature_note(record["body_temp_c"]))
    print("Blood pressure : " + str(record["systolic_bp"]) + "/" + str(record["diastolic_bp"]) + " mmHg")
    print("Blood sugar    : " + format(record["blood_sugar"], "g") + " mg/dL")
    print("Symptoms       : " + symptoms_text(record))
    print("")
    print("Illustrative diabetes indicator level    : " + diabetes_result["level"]
          + " (score " + str(diabetes_result["score"]) + ")")
    for reason in diabetes_result["reasons"]:
        print("   - " + reason)
    print("   " + assessment.LEVEL_MESSAGES[diabetes_result["level"]])
    print("")
    print("Illustrative hypertension indicator level: " + hypertension_result["level"]
          + " (score " + str(hypertension_result["score"]) + ")")
    for reason in hypertension_result["reasons"]:
        print("   - " + reason)
    print("   " + assessment.LEVEL_MESSAGES[hypertension_result["level"]])
    print("")
    show_disclaimer()


def show_records_table(rows):
    """Print a list of assessments as a simple table."""
    if len(rows) == 0:
        print("No records found.")
        return

    header = (format("ID", "<5") + format("Record", "<11") + format("Name", "<20")
              + format("Date", "<12") + format("Age", "<5") + format("Temp", "<7")
              + format("BP", "<9") + format("Sugar", "<7") + format("Diabetes", "<10")
              + "Hypertension")
    print(header)
    print("-" * len(header))

    for r in rows:
        bp_text = str(r["systolic_bp"]) + "/" + str(r["diastolic_bp"])
        line = (format(str(r["assessment_id"]), "<5") + format(r["record_id"], "<11")
                + format(r["full_name"][:18], "<20") + format(r["assessment_date"], "<12")
                + format(str(r["age"]), "<5") + format(str(r["body_temp_c"]), "<7")
                + format(bp_text, "<9") + format(format(r["blood_sugar"], "g"), "<7")
                + format(r["diabetes_level"], "<10") + r["hypertension_level"])
        print(line)

    print("")
    print("Total rows shown: " + str(len(rows)))
    print("(Levels are illustrative demo indicators, not diagnoses.)")


def show_level_summary(title, rows):
    """Print a GROUP BY summary such as 'Low: 3'."""
    print(title)
    if len(rows) == 0:
        print("   (no data)")
    for row in rows:
        print("   " + format(row["level"], "<10") + str(row["total"]))
