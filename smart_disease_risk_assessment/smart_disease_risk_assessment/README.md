# Smart Disease Risk Assessment System Using Python and SQL

A beginner-friendly, menu-driven **terminal** application built with **Core Python** and **SQLite** (Python's built-in `sqlite3` module). No external packages, web frameworks, APIs, or machine learning are used.

> ## IMPORTANT DISCLAIMER
> This project is an **educational demonstration** for learning Python and SQL.
> - The results are **illustrative risk indicators** from very simple example rules.
> - The cut-off numbers in the code are **invented examples chosen to keep the logic simple. They are NOT medically validated thresholds.**
> - The output is **NOT a validated clinical assessment and NOT a medical diagnosis.**
> - **Symptoms alone cannot identify any disease.**
> - For any real health question or concern, please **consult a qualified healthcare professional.**

---

## 1. What the program does

| Menu option | Feature |
|---|---|
| 1 | Add a new health assessment (enter data, validate it, assess it, show the result, save it) |
| 2 | View all saved assessments |
| 3 | View one assessment in full detail |
| 4 | Search records by record ID (exact) or by name (partial, any capitalisation) |
| 5 | View one person's previous assessment history (oldest first) |
| 6 | Update an assessment (levels are recalculated) |
| 7 | Delete an assessment (asks for confirmation) |
| 8 | Summary reports made with SQL queries |
| 9 | Load fictional sample data |
| 0 | Exit |

Health information collected: record ID, name, age, body temperature (Celsius), systolic and diastolic blood pressure (mmHg), blood sugar (mg/dL), and five yes/no symptoms (fatigue, excessive thirst, frequent urination, headache, dizziness).

---

## 2. Folder structure

```
smart_disease_risk_assessment/
|-- main.py            <- start the program here (menu + menu actions)
|-- database.py        <- all SQLite / SQL code
|-- assessment.py      <- the simple rule-based educational logic
|-- validation.py      <- input checking and "keep asking" functions
|-- display.py         <- functions that only print (tables, results)
|-- sample_data.py     <- fictional sample patients and a loader
|-- test_cases.py      <- automatic self-checking tests
|-- README.md          <- this file
|-- data/              <- created automatically; holds health_records.db
```

The `data/` folder and the database file `health_records.db` are **created automatically** the first time you run `main.py`.

---

## 3. Setup and run on Windows (Command Prompt)

### Step 1 - Check that Python is installed
Open **Command Prompt** (press the Windows key, type `cmd`, press Enter) and type:

```
python --version
```

You should see something like `Python 3.10.x` (Python 3.7 or newer works). If Windows says Python is not found, install it from https://www.python.org/downloads/ and tick **"Add Python to PATH"** during installation. On some computers the command is `py` instead of `python`; use whichever works.

No `pip install` is needed - everything used is built into Python.

### Step 2 - Extract the ZIP file
- **Using File Explorer:** right-click `smart_disease_risk_assessment.zip` -> **Extract All...** -> choose a folder (for example `C:\Projects`) -> **Extract**.
- **Using Command Prompt** (Windows 10/11), if the ZIP is in your Downloads folder:

```
cd %USERPROFILE%\Downloads
mkdir C:\Projects
tar -xf smart_disease_risk_assessment.zip -C C:\Projects
```

### Step 3 - Go into the project folder

```
cd C:\Projects\smart_disease_risk_assessment
dir
```

You should see `main.py`, `database.py`, `assessment.py` and the other files. (If File Explorer created an extra nested folder, `cd` into the inner `smart_disease_risk_assessment` folder that contains `main.py`.)

### Step 4 - Run the automatic tests (optional but recommended)

```
python test_cases.py
```

Expected ending:

```
Passed: 66   Failed: 0
All tests passed.
```

The tests use their own temporary database, so your real data is not affected.

### Step 5 - Start the application

```
python main.py
```

Type `9` to load the sample data, then try options `2`, `4`, `5` and `8`.

---

## 4. File-by-file explanation

### `main.py`
The program's entry point. It creates the tables, shows the menu in a loop, and calls the right function for each choice. Database errors are caught with `try / except sqlite3.Error`, so the program does not crash.

| Function | Purpose |
|---|---|
| `enter_health_information(current=None)` | Asks for age, temperature, blood pressure, blood sugar and the five symptoms using the validated `ask_...` functions. Re-asks both blood pressure numbers if systolic is not greater than diastolic. If `current` is given (update mode), pressing Enter keeps the old value. Returns a dictionary. |
| `add_new_assessment()` | Menu 1. Asks for record ID (and name if the person is new), collects health data, runs the assessment, saves it with today's date, and displays the result. |
| `view_all_assessments()` | Menu 2. Prints all assessments in a table. |
| `view_one_assessment()` | Menu 3. Prints one assessment with the reasons behind each level. |
| `search_records()` | Menu 4. Search by exact record ID or by part of a name. |
| `view_patient_history()` | Menu 5. Shows one patient's assessments, oldest first. |
| `update_existing_assessment()` | Menu 6. Re-enters values (Enter keeps old ones), recalculates levels, and runs an SQL `UPDATE`. |
| `delete_existing_assessment()` | Menu 7. Asks "are you sure?" and then runs an SQL `DELETE`. |
| `show_summaries()` | Menu 8. Prints the SQL-based summaries. |
| `load_sample_records()` | Menu 9. Loads the fictional sample patients. |
| `print_menu()` | Prints the menu text. |
| `main()` | Creates the tables and runs the menu loop until the user chooses 0. |

### `validation.py`
Two groups of functions. The `validate_...` functions check text and return `(True, value)` or `(False, message)` - they never call `input()`, so they are easy to test. The `ask_...` functions use `input()` inside a `while True` loop until the answer is valid.

| Function | Purpose |
|---|---|
| `validate_number(text, low, high, whole_number)` | Rejects empty text, letters, decimals where a whole number is needed, values out of range, and special values like `nan` / `inf`. Uses `try / except ValueError`. |
| `validate_record_id(text)` | 2-20 characters; letters, digits, `-`, `_` only; converted to UPPER CASE. |
| `validate_name(text)` | Not empty, max 50 characters, letters/spaces/`.`/`'`/`-` only; extra spaces removed. |
| `validate_yes_no(text)` | Accepts y / yes / n / no. Returns 1 or 0. |
| `validate_blood_pressure(systolic, diastolic)` | Systolic must be greater than diastolic. |
| `ask_number(...)`, `ask_record_id(...)`, `ask_name(...)`, `ask_yes_no(...)` | Keep asking until valid. `ask_number`, `ask_name` and `ask_yes_no` accept a `default` so Enter keeps an existing value during updates. |

### `assessment.py`
The educational rule-based logic (variables, `if / elif / else`, loops, lists, dictionaries - nothing more). It also holds the disclaimer text.

| Item | Purpose |
|---|---|
| `SYMPTOM_NAMES`, `DIABETES_SYMPTOMS`, `HYPERTENSION_SYMPTOMS`, `SYMPTOM_LABELS` | Lists and a dictionary describing the symptoms. |
| `DISCLAIMER`, `LEVEL_MESSAGES` | Educational wording shown with every result. |
| `score_to_level(score)` | 0-1 points -> "Low", 2-3 -> "Moderate", 4 or more -> "High". |
| `assess_diabetes(data)` | Adds example points for the blood sugar reading plus up to 2 points for related symptoms. Returns `{"score", "level", "reasons"}`. |
| `assess_hypertension(data)` | Adds example points for the blood pressure reading plus at most 1 point for headache/dizziness. Returns `{"score", "level", "reasons"}`. |
| `temperature_note(temp_c)` | A short information note about temperature. It is **not** used in either level. |
| `run_assessment(data)` | Runs both functions and returns both results. |

**The example point rules (illustrative only - NOT validated medical thresholds):**

| Demo | Reading | Points |
|---|---|---|
| Diabetes indicator | blood sugar below 100 / 100-125 / 126-199 / 200 or more mg/dL | 0 / 1 / 2 / 3 |
| Diabetes indicator | each of fatigue, excessive thirst, frequent urination (maximum 2 points in total) | +1 each |
| Hypertension indicator | below 120 systolic / 120+ / 130+ or 80+ diastolic / 140+ or 90+ / 180+ or 120+ | 0 / 1 / 2 / 3 / 4 |
| Hypertension indicator | headache or dizziness (maximum 1 point in total) | +1 |

Design choice: symptoms can add only a small, capped number of points, so symptoms alone can never produce a "High" level.

### `database.py`
Every SQL command is written with `?` placeholders (**parameterized queries**), so typed text is never pasted into SQL.

| Function | SQL used | Purpose |
|---|---|---|
| `get_connection()` | - | Opens the database, creates the `data` folder if needed, turns on `PRAGMA foreign_keys`. |
| `run_select(sql, params)` | any `SELECT` | Runs a SELECT and returns a list of dictionaries. |
| `run_change(sql, params)` | `INSERT`/`UPDATE`/`DELETE` | Runs a change and commits it. |
| `create_tables()` | `CREATE TABLE IF NOT EXISTS` | Creates both tables automatically at start-up. |
| `find_patient(record_id)` | `SELECT ... WHERE` | Finds a patient by exact record ID. |
| `add_patient(record_id, full_name)` | `INSERT` | Adds a patient. |
| `update_patient_name(patient_id, full_name)` | `UPDATE ... WHERE` | Changes a name. |
| `save_assessment(...)` | `INSERT` | Saves one assessment. |
| `get_all_assessments()` | `SELECT ... JOIN ... ORDER BY` | All assessments, newest first. |
| `get_assessment(assessment_id)` | `SELECT ... JOIN ... WHERE` | One assessment. |
| `search_by_record_id(record_id)` | `SELECT ... WHERE p.record_id = ?` | Exact ID search. |
| `search_by_name(name_part)` | `SELECT ... WHERE p.full_name LIKE ?` | Partial name search. |
| `get_patient_history(record_id)` | `SELECT ... ORDER BY date ASC` | A person's history, oldest first. |
| `update_assessment(...)` | `UPDATE ... SET ... WHERE` | Updates one assessment. |
| `delete_assessment(assessment_id)` | `DELETE ... WHERE` | Deletes one assessment. |
| `count_patients()`, `count_assessments()` | `SELECT COUNT(*)` | Totals. |
| `summary_by_diabetes_level()`, `summary_by_hypertension_level()` | `GROUP BY` | Counts per level. |
| `summary_averages()` | `COUNT`, `AVG`, `ROUND` | Averages over all assessments. |
| `summary_symptom_counts()` | `SUM` | How often each symptom was reported. |
| `summary_assessments_per_patient()` | `JOIN` + `GROUP BY` + `ORDER BY` | Assessments per person. |
| `summary_high_indicator_patients()` | `JOIN` + `WHERE ... OR` + `DISTINCT` + `ORDER BY` | People with at least one "High" demo level. |

### `display.py`
Only prints; no database access and no `input()`.

| Function | Purpose |
|---|---|
| `show_disclaimer()` | Prints the educational disclaimer. |
| `symptoms_text(record)` | Turns the 0/1 symptom fields into a readable line. |
| `show_result(record, diabetes_result, hypertension_result)` | Prints a full result with reasons and the disclaimer. |
| `show_records_table(rows)` | Prints a list of assessments as a table (or "No records found."). |
| `show_level_summary(title, rows)` | Prints a GROUP BY summary. |

### `sample_data.py`
| Item | Purpose |
|---|---|
| `make_data(...)` | Builds a health-data dictionary from simple arguments. |
| `SAMPLE_PATIENTS` | 8 fictional patients with 11 assessments in total. |
| `load_sample_data()` | Inserts them. Patients whose record ID already exists are skipped, so loading twice creates no duplicates. |

### `test_cases.py`
Contains 66 self-checking tests (validation, assessment logic, and database operations including an SQL-injection-style search text and the database `CHECK` constraint). It uses a separate file `data/test_health_records.db` that is deleted before and after the tests.

---

## 5. Database structure

Two tables connected by `patient_id` (one patient has many assessments).

```
patients                         assessments
--------                         -----------
patient_id (PK, auto)  <------+  assessment_id (PK, auto)
record_id  (TEXT, UNIQUE)     +- patient_id (FK -> patients, ON DELETE CASCADE)
full_name  (TEXT)                assessment_date (TEXT, YYYY-MM-DD)
                                 age (0-120)            body_temp_c (REAL)
                                 systolic_bp            diastolic_bp
                                 blood_sugar (REAL)
                                 fatigue, excessive_thirst, frequent_urination,
                                 headache, dizziness   (each 0 or 1, CHECKed)
                                 diabetes_level         hypertension_level
```

Symptoms are stored as `0` (no) or `1` (yes). The levels are stored as the words `Low`, `Moderate` or `High`.

### Main SQL commands used

```sql
-- CREATE TABLE (see database.py for the full statements)
CREATE TABLE IF NOT EXISTS patients (...);
CREATE TABLE IF NOT EXISTS assessments (... FOREIGN KEY (patient_id) REFERENCES patients (patient_id) ON DELETE CASCADE);

-- INSERT
INSERT INTO patients (record_id, full_name) VALUES (?, ?);
INSERT INTO assessments (patient_id, assessment_date, age, ...) VALUES (?, ?, ?, ...);

-- SELECT with JOIN, WHERE and ORDER BY
SELECT a.assessment_id, p.record_id, p.full_name, a.assessment_date, ...
FROM assessments a JOIN patients p ON a.patient_id = p.patient_id
WHERE p.record_id = ?
ORDER BY a.assessment_date ASC, a.assessment_id ASC;

-- Search by name (the % signs are added to the parameter, not to the SQL text)
... WHERE p.full_name LIKE ? ...

-- UPDATE
UPDATE assessments SET age = ?, body_temp_c = ?, ... WHERE assessment_id = ?;
UPDATE patients SET full_name = ? WHERE patient_id = ?;

-- DELETE
DELETE FROM assessments WHERE assessment_id = ?;

-- GROUP BY summary
SELECT diabetes_level AS level, COUNT(*) AS total
FROM assessments GROUP BY diabetes_level ORDER BY total DESC, level;

-- Averages
SELECT COUNT(*), ROUND(AVG(age),1), ROUND(AVG(blood_sugar),1) ... FROM assessments;

-- JOIN + GROUP BY: assessments per patient
SELECT p.record_id, p.full_name, COUNT(a.assessment_id) AS total
FROM patients p JOIN assessments a ON a.patient_id = p.patient_id
GROUP BY p.patient_id, p.record_id, p.full_name
ORDER BY total DESC, p.full_name;

-- JOIN + WHERE: patients with at least one 'High' demo level
SELECT DISTINCT p.record_id, p.full_name
FROM patients p JOIN assessments a ON a.patient_id = p.patient_id
WHERE a.diabetes_level = ? OR a.hypertension_level = ?
ORDER BY p.full_name;
```

---

## 6. Sample data (fictional)

Loaded with menu option **9**. All names and values are invented.

| Record ID | Name | Assessments |
|---|---|---|
| P001 | Aarav Sharma | 2 |
| P002 | Priya Nair | 2 |
| P003 | Rahul Verma | 2 |
| P004 | Sneha Iyer | 1 |
| P005 | Mohammed Khan | 1 |
| P006 | Anita Das | 1 |
| P007 | Karthik Reddy | 1 |
| P008 | Meera Joshi | 1 |

---

## 7. Testing

### 7.1 Automatic tests
```
python test_cases.py
```

### 7.2 Manual test cases (type these into `python main.py`)

| # | What to do | Expected result |
|---|---|---|
| 1 | Menu `2` on a fresh database | "No records found." |
| 2 | Menu `9`, then `2` | 8 sample patients added; 11 rows listed |
| 3 | Menu `9` a second time | "Sample patients are already in the database." |
| 4 | Menu `4` -> `1` -> `p003` | 2 rows for P003 (lower-case input is accepted) |
| 5 | Menu `4` -> `2` -> `sharma` | Aarav Sharma's rows |
| 6 | Menu `5` -> `P001` | 2 rows, oldest first |
| 7 | Menu `5` -> `ZZ99` | "No patient found with record ID ZZ99." |
| 8 | Menu `1`, record ID `bad id` | Error message, asks again |
| 9 | Menu `1`, age `abc`, then `-3`, then `200` | Three different error messages, asks again each time |
| 10 | Menu `1`, press Enter on an empty temperature | "This value is required..." |
| 11 | Menu `1`, systolic `80`, diastolic `90` | "Systolic must be greater than diastolic", asks both again |
| 12 | Menu `1`, symptom answer `maybe` | "Please answer y (yes) or n (no)." |
| 13 | Menu `1`, record `P004`, valid values | Existing patient is found; result and disclaimer are shown; "Saved successfully" |
| 14 | Menu `6` -> assessment ID, press Enter on most prompts, enter a new blood sugar | Levels are recalculated; "updated" |
| 15 | Menu `7` -> ID -> `n` | "Delete cancelled." |
| 16 | Menu `7` -> ID -> `y` | "1 assessment deleted." |
| 17 | Menu `7` -> ID `999` | "No assessment found with ID 999." |
| 18 | Menu `8` | Counts per level, averages, symptom counts, per-patient counts, "High" list |
| 19 | Menu input `x` or `12` | "Invalid choice." (no crash) |
| 20 | Press `Ctrl+C` | The program closes politely |

### 7.3 Start over with an empty database
Close the program, then delete the database file:

```
del data\health_records.db
```

---

## 8. Concepts demonstrated

Variables, `input()`, `print()`, `if / elif / else`, `while` and `for` loops, functions, lists, dictionaries, `try / except`, the built-in `sqlite3` module, parameterized queries, and the SQL commands `CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`, `WHERE`, `ORDER BY`, `GROUP BY`, aggregate functions, and `JOIN`. There are no classes, decorators, or advanced techniques.

## 9. Limitations

- This is a teaching project; the rules are deliberately simple and are **not** medical guidance.
- Blood sugar is entered in mg/dL and temperature in degrees Celsius; no unit conversion is provided.
- There is no login or encryption. Do **not** enter real patient information.
- Only a small number of example fields are used; real clinical evaluation considers far more than this program can.

**Always consult a qualified healthcare professional for any real health evaluation.**
