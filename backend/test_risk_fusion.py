from app.ai.risk_engine import calculate_risk_score


def print_result(title, result):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    print(
        f"Risk Score : {result['risk_score']}/100"
    )

    print(
        f"Risk Level : {result['risk_level']}"
    )

    print("\nComponents:")

    for name, component in result["components"].items():

        print(
            f"  {name}: "
            f"{component['risk_contribution']} "
            f"/ {component['weight']}"
        )

    print("\nReasons:")

    for reason in result["reasons"]:
        print(f"  - {reason}")


def main():

    # ========================================================
    # TEST 1 - Face unavailable
    # ========================================================

    result_1 = calculate_risk_score(
        ocr_confidence=0.99,
        image_quality=0.75,
        consistency_score=1.0,
        forgery_score=0.0,
        face_similarity=None,
        face_signal="unavailable",
    )

    print_result(
        "TEST 1 - FACE UNAVAILABLE",
        result_1,
    )

    # ========================================================
    # TEST 2 - Supportive face
    # ========================================================

    result_2 = calculate_risk_score(
        ocr_confidence=0.99,
        image_quality=0.75,
        consistency_score=1.0,
        forgery_score=0.0,
        face_similarity=0.9299,
        face_signal="supportive",
    )

    print_result(
        "TEST 2 - SUPPORTIVE FACE",
        result_2,
    )

    # ========================================================
    # TEST 3 - Inconclusive face
    # ========================================================

    result_3 = calculate_risk_score(
        ocr_confidence=0.99,
        image_quality=0.75,
        consistency_score=1.0,
        forgery_score=0.0,
        face_similarity=0.40,
        face_signal="inconclusive",
    )

    print_result(
        "TEST 3 - INCONCLUSIVE FACE",
        result_3,
    )

    # ========================================================
    # TEST 4 - Not supportive face
    # ========================================================

    result_4 = calculate_risk_score(
        ocr_confidence=0.99,
        image_quality=0.75,
        consistency_score=1.0,
        forgery_score=0.0,
        face_similarity=0.20,
        face_signal="not_supportive",
    )

    print_result(
        "TEST 4 - NOT SUPPORTIVE FACE",
        result_4,
    )


if __name__ == "__main__":
    main()