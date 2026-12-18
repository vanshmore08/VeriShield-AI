import re
from datetime import datetime


def validate_date(date_value):
    """
    Validate date in DD/MM/YYYY or DD-MM-YYYY format.
    """

    if not date_value:
        return False

    try:
        normalized = date_value.replace("-", "/")

        datetime.strptime(
            normalized,
            "%d/%m/%Y"
        )

        return True

    except ValueError:
        return False


def validate_name(name):
    """
    Validate extracted name.
    """

    if not name:
        return False

    # Name should contain letters and spaces.
    # Allows common characters like apostrophe and dot.
    pattern = r"^[A-Z][A-Z .']+$"

    return bool(
        re.fullmatch(
            pattern,
            name.upper().strip()
        )
    )


def validate_gender(gender):
    """
    Validate gender value.
    """

    if not gender:
        return False

    return gender.upper() in {
        "MALE",
        "FEMALE",
        "OTHER",
    }


def validate_id_number(id_number):
    """
    Basic ID number validation.

    Allows:
    - Letters
    - Numbers
    - X masking characters
    - Spaces
    - Hyphens
    """

    if not id_number:
        return False

    cleaned = id_number.strip()

    pattern = r"^[A-Z0-9X][A-Z0-9X -]{3,30}$"

    return bool(
        re.fullmatch(
            pattern,
            cleaned.upper()
        )
    )


def validate_address(address):
    """
    Basic address validation.
    """

    if not address:
        return False

    cleaned = address.strip()

    # Address should have at least 5 characters.
    if len(cleaned) < 5:
        return False

    return True


def calculate_consistency(extracted_fields):
    """
    Analyze extracted document fields and calculate
    a consistency score.

    Returns:
        score
        level
        checks
        issues
    """

    checks = {}
    issues = []

    # --------------------------------------------------------
    # NAME
    # --------------------------------------------------------

    name = extracted_fields.get("name")

    name_valid = validate_name(name)

    checks["name"] = {
        "present": bool(name),
        "valid": name_valid,
    }

    if not name:
        issues.append("Name is missing.")

    elif not name_valid:
        issues.append("Name format appears invalid.")

    # --------------------------------------------------------
    # DATE OF BIRTH
    # --------------------------------------------------------

    dob = extracted_fields.get(
        "date_of_birth"
    )

    dob_valid = validate_date(dob)

    checks["date_of_birth"] = {
        "present": bool(dob),
        "valid": dob_valid,
    }

    if not dob:
        issues.append(
            "Date of birth is missing."
        )

    elif not dob_valid:
        issues.append(
            "Date of birth format is invalid."
        )

    # --------------------------------------------------------
    # GENDER
    # --------------------------------------------------------

    gender = extracted_fields.get(
        "gender"
    )

    gender_valid = validate_gender(
        gender
    )

    checks["gender"] = {
        "present": bool(gender),
        "valid": gender_valid,
    }

    if not gender:
        issues.append(
            "Gender is missing."
        )

    elif not gender_valid:
        issues.append(
            "Gender value is invalid."
        )

    # --------------------------------------------------------
    # ID NUMBER
    # --------------------------------------------------------

    id_number = extracted_fields.get(
        "id_number"
    )

    id_valid = validate_id_number(
        id_number
    )

    checks["id_number"] = {
        "present": bool(id_number),
        "valid": id_valid,
    }

    if not id_number:
        issues.append(
            "ID number is missing."
        )

    elif not id_valid:
        issues.append(
            "ID number format appears invalid."
        )

    # --------------------------------------------------------
    # ADDRESS
    # --------------------------------------------------------

    address = extracted_fields.get(
        "address"
    )

    address_valid = validate_address(
        address
    )

    checks["address"] = {
        "present": bool(address),
        "valid": address_valid,
    }

    if not address:
        issues.append(
            "Address is missing."
        )

    elif not address_valid:
        issues.append(
            "Address appears too short or invalid."
        )

    # --------------------------------------------------------
    # ISSUE DATE
    # --------------------------------------------------------

    issue_date = extracted_fields.get(
        "issue_date"
    )

    issue_date_valid = validate_date(
        issue_date
    )

    checks["issue_date"] = {
        "present": bool(issue_date),
        "valid": issue_date_valid,
    }

    if not issue_date:
        issues.append(
            "Issue date is missing."
        )

    elif not issue_date_valid:
        issues.append(
            "Issue date format is invalid."
        )

    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    total_checks = len(checks)

    passed_checks = sum(
        1
        for check in checks.values()
        if check["present"] and check["valid"]
    )

    if total_checks > 0:
        consistency_score = (
            passed_checks / total_checks
        )
    else:
        consistency_score = 0.0

    consistency_score = round(
        consistency_score,
        2
    )

    # --------------------------------------------------------
    # LEVEL
    # --------------------------------------------------------

    if consistency_score >= 0.85:
        consistency_level = "good"

    elif consistency_score >= 0.60:
        consistency_level = "medium"

    else:
        consistency_level = "poor"

    return {
        "score": consistency_score,
        "level": consistency_level,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "checks": checks,
        "issues": issues,
    }