"""
validation.py
-------------
Functions that check (validate) what the user types.

There are two kinds of functions here:
  1. validate_...()  -> check a piece of text and return (True, value) or (False, message).
                        These never call input(), so they are easy to test.
  2. ask_...()       -> keep asking the user (using input()) until the answer is valid.
"""


# ---------------------------------------------------------------------------
# Part 1: pure checking functions (no input() here)
# ---------------------------------------------------------------------------

def validate_number(text, low, high, whole_number):
    """Check that text is a number between low and high.

    whole_number=True  -> only whole numbers such as 45 are accepted.
    whole_number=False -> decimals such as 36.8 are accepted.
    Returns (True, number) when valid, otherwise (False, error_message).
    """
    text = text.strip()

    if text == "":
        return False, "This value is required and cannot be empty."

    try:
        if whole_number:
            value = int(text)
        else:
            value = float(text)
    except ValueError:
        if whole_number:
            return False, "Please enter a whole number (for example 45)."
        return False, "Please enter a number (for example 36.8)."

    # Written this way so that special values such as nan or inf are rejected too.
    if not (low <= value <= high):
        return False, "Value must be between " + str(low) + " and " + str(high) + "."

    return True, value


def validate_record_id(text):
    """Record ID: 2-20 characters, letters/digits/hyphen/underscore only.
    The ID is converted to UPPER CASE so 'p001' and 'P001' are the same."""
    text = text.strip().upper()

    if text == "":
        return False, "Record ID cannot be empty."
    if len(text) < 2 or len(text) > 20:
        return False, "Record ID must be 2 to 20 characters long."

    for ch in text:
        if not (ch.isascii() and (ch.isalnum() or ch in "-_")):
            return False, "Record ID may contain only letters, digits, '-' and '_'."

    return True, text


def validate_name(text):
    """Name: not empty, at most 50 characters, letters/spaces/. ' - only."""
    text = " ".join(text.split())  # removes extra spaces

    if text == "":
        return False, "Name cannot be empty."
    if len(text) > 50:
        return False, "Name must be 50 characters or fewer."

    has_letter = False
    for ch in text:
        if ch.isalpha():
            has_letter = True
        elif ch not in " .'-":
            return False, "Name may contain only letters, spaces, '.', ''' and '-'."

    if not has_letter:
        return False, "Name must contain at least one letter."

    return True, text


def validate_yes_no(text):
    """Accepts y / yes / n / no (any capitalisation). Returns (True, 1) or (True, 0)."""
    answer = text.strip().lower()

    if answer in ("y", "yes"):
        return True, 1
    elif answer in ("n", "no"):
        return True, 0
    else:
        return False, "Please answer y (yes) or n (no)."


def validate_blood_pressure(systolic, diastolic):
    """The top number (systolic) must be larger than the bottom number (diastolic)."""
    if systolic <= diastolic:
        return False, "Systolic (top number) must be greater than diastolic (bottom number)."
    return True, ""


# ---------------------------------------------------------------------------
# Part 2: functions that keep asking until the answer is valid
# ---------------------------------------------------------------------------

def ask_number(prompt, low, high, whole_number, default=None):
    """Ask for a number. If default is given, pressing Enter keeps the default."""
    while True:
        full_prompt = prompt
        if default is not None:
            full_prompt = full_prompt + " [Enter = keep " + str(default) + "]"

        text = input(full_prompt + ": ")

        if text.strip() == "" and default is not None:
            return default

        ok, result = validate_number(text, low, high, whole_number)
        if ok:
            return result
        print("  Invalid input: " + result)


def ask_record_id(prompt="Enter patient record ID (example P001)"):
    """Ask for a record ID until it is valid."""
    while True:
        text = input(prompt + ": ")
        ok, result = validate_record_id(text)
        if ok:
            return result
        print("  Invalid input: " + result)


def ask_name(prompt="Enter patient full name", default=None):
    """Ask for a name. If default is given, pressing Enter keeps the default."""
    while True:
        full_prompt = prompt
        if default is not None:
            full_prompt = full_prompt + " [Enter = keep " + default + "]"

        text = input(full_prompt + ": ")

        if text.strip() == "" and default is not None:
            return default

        ok, result = validate_name(text)
        if ok:
            return result
        print("  Invalid input: " + result)


def ask_yes_no(prompt, default=None):
    """Ask a yes/no question. Returns 1 for yes and 0 for no.
    If default (1 or 0) is given, pressing Enter keeps it."""
    while True:
        full_prompt = prompt + " (y/n)"
        if default is not None:
            if default == 1:
                full_prompt = full_prompt + " [Enter = keep yes]"
            else:
                full_prompt = full_prompt + " [Enter = keep no]"

        text = input(full_prompt + ": ")

        if text.strip() == "" and default is not None:
            return default

        ok, result = validate_yes_no(text)
        if ok:
            return result
        print("  Invalid input: " + result)
