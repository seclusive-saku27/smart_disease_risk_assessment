"""
database.py
-----------
All SQLite (sqlite3) code lives here. Every SQL command uses ? placeholders
(parameterized queries), so user text is never pasted directly into SQL.
"""

import os
import sqlite3

# The database file is stored in the "data" folder next to this file.
# (test_cases.py changes this variable so tests use a separate database.)
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_FOLDER, "data", "health_records.db")

# A reusable SELECT that JOINs the two tables. Extra WHERE / ORDER BY parts
# are added to the end of it in the functions below.
ASSESSMENT_SELECT = """
    SELECT a.assessment_id, p.record_id, p.full_name, a.assessment_date,
           a.age, a.body_temp_c, a.systolic_bp, a.diastolic_bp, a.blood_sugar,
           a.fatigue, a.excessive_thirst, a.frequent_urination,
           a.headache, a.dizziness, a.diabetes_level, a.hypertension_level
    FROM assessments a
    JOIN patients p ON a.patient_id = p.patient_id
"""


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------

def get_connection():
    """Open the database (the file and its folder are created if missing)."""
    folder = os.path.dirname(DB_FILE)
    if folder != "" and not os.path.exists(folder):
        os.makedirs(folder)

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row            # lets us read columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # make SQLite enforce FOREIGN KEYs
    return conn


def run_select(sql, params=()):
    """Run a SELECT and return the rows as a list of dictionaries."""
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def run_change(sql, params=()):
    """Run INSERT / UPDATE / DELETE. Returns (rows_changed, last_inserted_id)."""
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.rowcount, cursor.lastrowid
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# CREATE TABLE
# ---------------------------------------------------------------------------

def create_tables():
    """Create both tables if they do not exist yet (runs every time the program starts)."""
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                patient_id  INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id   TEXT NOT NULL UNIQUE,
                full_name   TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                assessment_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id          INTEGER NOT NULL,
                assessment_date     TEXT NOT NULL,
                age                 INTEGER NOT NULL CHECK (age BETWEEN 0 AND 120),
                body_temp_c         REAL NOT NULL,
                systolic_bp         INTEGER NOT NULL,
                diastolic_bp        INTEGER NOT NULL,
                blood_sugar         REAL NOT NULL,
                fatigue             INTEGER NOT NULL DEFAULT 0 CHECK (fatigue IN (0, 1)),
                excessive_thirst    INTEGER NOT NULL DEFAULT 0 CHECK (excessive_thirst IN (0, 1)),
                frequent_urination  INTEGER NOT NULL DEFAULT 0 CHECK (frequent_urination IN (0, 1)),
                headache            INTEGER NOT NULL DEFAULT 0 CHECK (headache IN (0, 1)),
                dizziness           INTEGER NOT NULL DEFAULT 0 CHECK (dizziness IN (0, 1)),
                diabetes_level      TEXT NOT NULL,
                hypertension_level  TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients (patient_id) ON DELETE CASCADE
            )
        """)
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Patients table
# ---------------------------------------------------------------------------

def find_patient(record_id):
    """Return the patient dictionary for an exact record ID, or None."""
    rows = run_select(
        "SELECT patient_id, record_id, full_name FROM patients WHERE record_id = ?",
        (record_id,))
    if len(rows) == 0:
        return None
    return rows[0]


def add_patient(record_id, full_name):
    """INSERT a new patient and return the new patient_id."""
    rows_changed, new_id = run_change(
        "INSERT INTO patients (record_id, full_name) VALUES (?, ?)",
        (record_id, full_name))
    return new_id


def update_patient_name(patient_id, full_name):
    """UPDATE the name of a patient. Returns the number of rows changed."""
    rows_changed, last_id = run_change(
        "UPDATE patients SET full_name = ? WHERE patient_id = ?",
        (full_name, patient_id))
    return rows_changed


# ---------------------------------------------------------------------------
# Assessments table: INSERT / SELECT / UPDATE / DELETE
# ---------------------------------------------------------------------------

def save_assessment(patient_id, assessment_date, data, diabetes_level, hypertension_level):
    """INSERT one assessment row and return its new assessment_id."""
    rows_changed, new_id = run_change(
        """INSERT INTO assessments
           (patient_id, assessment_date, age, body_temp_c, systolic_bp, diastolic_bp,
            blood_sugar, fatigue, excessive_thirst, frequent_urination, headache,
            dizziness, diabetes_level, hypertension_level)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (patient_id, assessment_date, data["age"], data["body_temp_c"],
         data["systolic_bp"], data["diastolic_bp"], data["blood_sugar"],
         data["fatigue"], data["excessive_thirst"], data["frequent_urination"],
         data["headache"], data["dizziness"], diabetes_level, hypertension_level))
    return new_id


def get_all_assessments():
    """SELECT every assessment (JOIN with patients), newest first."""
    return run_select(ASSESSMENT_SELECT + " ORDER BY a.assessment_date DESC, a.assessment_id DESC")


def get_assessment(assessment_id):
    """SELECT one assessment by its assessment_id. Returns a dictionary or None."""
    rows = run_select(ASSESSMENT_SELECT + " WHERE a.assessment_id = ?", (assessment_id,))
    if len(rows) == 0:
        return None
    return rows[0]


def search_by_record_id(record_id):
    """SELECT all assessments for an exact record ID."""
    return run_select(
        ASSESSMENT_SELECT + " WHERE p.record_id = ? ORDER BY a.assessment_date DESC, a.assessment_id DESC",
        (record_id,))


def search_by_name(name_part):
    """SELECT all assessments whose patient name contains the given text.
    LIKE with % signs means 'contains'. The % signs are added to the PARAMETER,
    not typed into the SQL text."""
    return run_select(
        ASSESSMENT_SELECT + " WHERE p.full_name LIKE ? ORDER BY p.full_name, a.assessment_date DESC",
        ("%" + name_part + "%",))


def get_patient_history(record_id):
    """SELECT the history of one patient, oldest first, so changes over time are easy to see."""
    return run_select(
        ASSESSMENT_SELECT + " WHERE p.record_id = ? ORDER BY a.assessment_date ASC, a.assessment_id ASC",
        (record_id,))


def update_assessment(assessment_id, data, diabetes_level, hypertension_level):
    """UPDATE the health values (and recalculated levels) of one assessment."""
    rows_changed, last_id = run_change(
        """UPDATE assessments
           SET age = ?, body_temp_c = ?, systolic_bp = ?, diastolic_bp = ?, blood_sugar = ?,
               fatigue = ?, excessive_thirst = ?, frequent_urination = ?,
               headache = ?, dizziness = ?, diabetes_level = ?, hypertension_level = ?
           WHERE assessment_id = ?""",
        (data["age"], data["body_temp_c"], data["systolic_bp"], data["diastolic_bp"],
         data["blood_sugar"], data["fatigue"], data["excessive_thirst"],
         data["frequent_urination"], data["headache"], data["dizziness"],
         diabetes_level, hypertension_level, assessment_id))
    return rows_changed


def delete_assessment(assessment_id):
    """DELETE one assessment. Returns the number of rows deleted (0 or 1)."""
    rows_changed, last_id = run_change(
        "DELETE FROM assessments WHERE assessment_id = ?",
        (assessment_id,))
    return rows_changed


# ---------------------------------------------------------------------------
# Summary queries (GROUP BY, aggregate functions, JOIN, ORDER BY)
# ---------------------------------------------------------------------------

def count_patients():
    """Total number of patients."""
    rows = run_select("SELECT COUNT(*) AS total FROM patients")
    return rows[0]["total"]


def count_assessments():
    """Total number of assessments."""
    rows = run_select("SELECT COUNT(*) AS total FROM assessments")
    return rows[0]["total"]


def summary_by_diabetes_level():
    """How many assessments fall in each diabetes indicator level (GROUP BY)."""
    return run_select(
        """SELECT diabetes_level AS level, COUNT(*) AS total
           FROM assessments
           GROUP BY diabetes_level
           ORDER BY total DESC, level""")


def summary_by_hypertension_level():
    """How many assessments fall in each hypertension indicator level (GROUP BY)."""
    return run_select(
        """SELECT hypertension_level AS level, COUNT(*) AS total
           FROM assessments
           GROUP BY hypertension_level
           ORDER BY total DESC, level""")


def summary_averages():
    """Averages over all assessments (aggregate functions COUNT and AVG)."""
    rows = run_select(
        """SELECT COUNT(*) AS total,
                  ROUND(AVG(age), 1)          AS avg_age,
                  ROUND(AVG(body_temp_c), 2)  AS avg_temp,
                  ROUND(AVG(systolic_bp), 1)  AS avg_systolic,
                  ROUND(AVG(diastolic_bp), 1) AS avg_diastolic,
                  ROUND(AVG(blood_sugar), 1)  AS avg_sugar
           FROM assessments""")
    return rows[0]


def summary_symptom_counts():
    """How many assessments reported each symptom (SUM of the 0/1 columns)."""
    rows = run_select(
        """SELECT SUM(fatigue) AS fatigue,
                  SUM(excessive_thirst) AS excessive_thirst,
                  SUM(frequent_urination) AS frequent_urination,
                  SUM(headache) AS headache,
                  SUM(dizziness) AS dizziness
           FROM assessments""")
    return rows[0]


def summary_assessments_per_patient():
    """Number of assessments per patient (JOIN + GROUP BY + ORDER BY)."""
    return run_select(
        """SELECT p.record_id, p.full_name, COUNT(a.assessment_id) AS total
           FROM patients p
           JOIN assessments a ON a.patient_id = p.patient_id
           GROUP BY p.patient_id, p.record_id, p.full_name
           ORDER BY total DESC, p.full_name""")


def summary_high_indicator_patients():
    """Patients having at least one 'High' demonstration level (JOIN + WHERE + ORDER BY)."""
    return run_select(
        """SELECT DISTINCT p.record_id, p.full_name
           FROM patients p
           JOIN assessments a ON a.patient_id = p.patient_id
           WHERE a.diabetes_level = ? OR a.hypertension_level = ?
           ORDER BY p.full_name""",
        ("High", "High"))
