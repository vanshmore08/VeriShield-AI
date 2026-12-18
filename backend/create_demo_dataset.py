import os
import cv2
from PIL import Image, ImageDraw, ImageFont


OUTPUT_DIR = (
    r"C:\Users\Vansh\Desktop\VeriShield AI"
    r"\sample_documents\demo_tests"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ============================================================
# FONT
# ============================================================

try:
    font = ImageFont.truetype(
        "arial.ttf",
        24
    )
except Exception:
    font = ImageFont.load_default()


# ============================================================
# DOCUMENT CREATOR
# ============================================================

def create_document(
    filename,
    include_dob=True,
    include_gender=True,
    include_id=True,
    include_address=True,
    include_issue_date=True,
    invalid_dob=False,
):
    width = 1000
    height = 700

    image = Image.new(
        "RGB",
        (width, height),
        "white"
    )

    draw = ImageDraw.Draw(image)

    draw.text(
        (60, 50),
        "IDENTITY DOCUMENT",
        fill="black",
        font=font
    )

    y = 130

    draw.text(
        (60, y),
        "Name : RAHUL SHARMA",
        fill="black",
        font=font
    )

    y += 60

    if include_dob:

        dob = (
            "99/99/2025"
            if invalid_dob
            else "15/04/2002"
        )

        draw.text(
            (60, y),
            f"Date of Birth: {dob}",
            fill="black",
            font=font
        )

        y += 60

    if include_gender:

        draw.text(
            (60, y),
            "Gender : MALE",
            fill="black",
            font=font
        )

        y += 60

    if include_id:

        draw.text(
            (60, y),
            "ID Number : XXXX XXXX 1234",
            fill="black",
            font=font
        )

        y += 60

    if include_address:

        draw.text(
            (60, y),
            "Address : 123 Sample Road",
            fill="black",
            font=font
        )

        y += 60

        draw.text(
            (60, y),
            "Pune, Maharashtra",
            fill="black",
            font=font
        )

        y += 60

    if include_issue_date:

        draw.text(
            (60, y),
            "Issue Date : 10/01/2025",
            fill="black",
            font=font
        )

    path = os.path.join(
        OUTPUT_DIR,
        filename
    )

    image.save(path)

    print(
        f"Created: {path}"
    )


# ============================================================
# 1. CLEAN DOCUMENT
# ============================================================

create_document(
    "01_clean_document.png"
)


# ============================================================
# 2. MISSING FIELDS
# ============================================================

create_document(
    "02_missing_fields.png",
    include_gender=False,
    include_address=False,
)


# ============================================================
# 3. INVALID DATE
# ============================================================

create_document(
    "03_invalid_date.png",
    invalid_dob=True,
)


# ============================================================
# 4. LOW QUALITY IMAGE
# ============================================================

create_document(
    "04_low_quality_source.png"
)

low_quality_path = os.path.join(
    OUTPUT_DIR,
    "04_low_quality_source.png"
)

image = cv2.imread(
    low_quality_path
)

if image is not None:

    image = cv2.resize(
        image,
        (300, 210),
        interpolation=cv2.INTER_AREA
    )

    image = cv2.GaussianBlur(
        image,
        (9, 9),
        0
    )

    cv2.imwrite(
        os.path.join(
            OUTPUT_DIR,
            "04_low_quality.png"
        ),
        image
    )


# ============================================================
# 5. VISUALLY MODIFIED TEST
# ============================================================

create_document(
    "05_visual_test_base.png"
)

visual_path = os.path.join(
    OUTPUT_DIR,
    "05_visual_test_base.png"
)

image = cv2.imread(
    visual_path
)

if image is not None:

    # Add a visible modified block.
    cv2.rectangle(
        image,
        (600, 180),
        (900, 260),
        (0, 0, 0),
        -1
    )

    cv2.imwrite(
        os.path.join(
            OUTPUT_DIR,
            "05_visual_test.png"
        ),
        image
    )


print(
    "\nDemo dataset creation completed."
)