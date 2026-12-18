from app.ai.face_verification import compare_faces


# ============================================================
# TEST IMAGES
# ============================================================

REFERENCE_IMAGE = (
    r"C:\Users\Vansh\Desktop\VeriShield AI"
    r"\sample_documents\face_reference.jpg"
)

DOCUMENT_IMAGE = (
    r"C:\Users\Vansh\Desktop\VeriShield AI"
    r"\sample_documents\demo_tests"
    r"\face_document_test.png"
)


# ============================================================
# MAIN TEST
# ============================================================

def main():
    print("\nSTARTING FACE VERIFICATION TEST")
    print("=" * 50)

    print(f"Reference image:")
    print(REFERENCE_IMAGE)

    print()

    print(f"Document image:")
    print(DOCUMENT_IMAGE)

    print()
    print("=" * 50)

    result = compare_faces(
        reference_image_path=REFERENCE_IMAGE,
        document_image_path=DOCUMENT_IMAGE,
    )

    print("\nFACE VERIFICATION RESULT")
    print("=" * 50)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 50)


if __name__ == "__main__":
    main()