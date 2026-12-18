import re


def clean_field(value):
    """Clean extracted OCR field values."""

    if not value:
        return None

    value = re.sub(r"\s+", " ", value)
    value = value.strip(" :;,-/|")

    return value if value else None


def extract_fields(ocr_text):
    """
    Extract structured identity/document fields
    from individual OCR tokens or combined OCR text.

    AI ASSISTS. OFFICER DECIDES.
    """

    result = {
        "name": None,
        "date_of_birth": None,
        "gender": None,
        "id_number": None,
        "address": None,
        "issue_date": None,
    }

    if not ocr_text:
        return result

    # Convert OCR output into normalized text.
    if isinstance(ocr_text, (list, tuple)):
        lines = [
            str(line).strip()
            for line in ocr_text
            if line and str(line).strip()
        ]
    else:
        lines = [
            line.strip()
            for line in str(ocr_text).splitlines()
            if line.strip()
        ]

    full_text = re.sub(
        r"\s+",
        " ",
        " ".join(lines)
    ).strip()

    # --------------------------------------------------
    # NAME
    # --------------------------------------------------

    name_match = re.search(
        r"\bname\b\s*[:\-]?\s*(.*?)"
        r"(?=\bdate\s+of\s+birth\b|\bgender\b|"
        r"\bid\s+number\b|\baddress\b|\bissue\s+date\b|$)",
        full_text,
        re.IGNORECASE,
    )

    if name_match:
        name = clean_field(name_match.group(1))

        if name and re.fullmatch(
            r"[A-Za-z][A-Za-z .'-]*",
            name
        ):
            result["name"] = name.upper()

    # --------------------------------------------------
    # DATE OF BIRTH
    # --------------------------------------------------

    dob_match = re.search(
        r"\bdate\s+of\s+birth\b\s*[:\-]?\s*"
        r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        full_text,
        re.IGNORECASE,
    )

    if dob_match:
        result["date_of_birth"] = dob_match.group(1)

    # --------------------------------------------------
    # GENDER
    # --------------------------------------------------

    gender_match = re.search(
        r"\bgender\b\s*[:\-]?\s*"
        r"(male|female|other)\b",
        full_text,
        re.IGNORECASE,
    )

    if gender_match:
        result["gender"] = gender_match.group(1).upper()

    # --------------------------------------------------
    # ID NUMBER
    # --------------------------------------------------

    id_match = re.search(
        r"\bid\s+number\b\s*[:\-]?\s*"
        r"([A-Z0-9X][A-Z0-9X \-]{2,30}?)"
        r"(?=\s+\baddress\b|\s+\bissue\s+date\b|$)",
        full_text,
        re.IGNORECASE,
    )

    if id_match:
        result["id_number"] = clean_field(
            id_match.group(1)
        )

    # --------------------------------------------------
    # ADDRESS
    # --------------------------------------------------

    address_match = re.search(
        r"\baddress\b\s*[:\-]?\s*(.*?)"
        r"(?=\bissue\s+date\b|$)",
        full_text,
        re.IGNORECASE,
    )

    if address_match:
        address = clean_field(
            address_match.group(1)
        )

        if address:
            address = re.sub(
                r"\s*,\s*",
                ", ",
                address
            )

            address = re.sub(
                r",{2,}",
                ",",
                address
            )

            result["address"] = clean_field(address)

    # --------------------------------------------------
    # ISSUE DATE
    # --------------------------------------------------

    issue_match = re.search(
        r"\bissue\s+date\b\s*[:\-]?\s*"
        r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        full_text,
        re.IGNORECASE,
    )

    if issue_match:
        result["issue_date"] = issue_match.group(1)

    return result