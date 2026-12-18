# ============================================================
# VeriShield AI - Risk Engine
# Phase 5: Risk Engine + Signal Fusion
# ============================================================


def calculate_risk_score(
    ocr_confidence: float = 1.0,
    image_quality: float = 1.0,
    consistency_score: float = 1.0,
    forgery_score: float = 0.0,
    face_similarity: float | None = None,
    face_signal: str = "unavailable",
):
    """
    Calculate fused document screening risk.

    Signals:
        OCR confidence       -> 20%
        Image quality        -> 15%
        Consistency          -> 25%
        Forgery              -> 30%
        Face verification    -> 10%

    Face verification is optional.
    When unavailable, it contributes 0 risk.

    IMPORTANT:
    The result is an automated screening signal and
    does not establish authenticity or identity.
    """

    # ========================================================
    # WEIGHTS
    # ========================================================

    OCR_WEIGHT = 20
    IMAGE_WEIGHT = 15
    CONSISTENCY_WEIGHT = 25
    FORGERY_WEIGHT = 30
    FACE_WEIGHT = 10

    # ========================================================
    # NORMALIZE INPUTS
    # ========================================================

    ocr_confidence = max(
        0.0,
        min(
            float(ocr_confidence),
            1.0,
        ),
    )

    image_quality = max(
        0.0,
        min(
            float(image_quality),
            1.0,
        ),
    )

    consistency_score = max(
        0.0,
        min(
            float(consistency_score),
            1.0,
        ),
    )

    forgery_score = max(
        0.0,
        min(
            float(forgery_score),
            1.0,
        ),
    )

    # ========================================================
    # NORMALIZE FACE INPUT
    # ========================================================

    if face_similarity is not None:
        face_similarity = max(
            0.0,
            min(
                float(face_similarity),
                1.0,
            ),
        )

    face_signal = (
        face_signal or "unavailable"
    ).lower().strip()

    # ========================================================
    # OCR RISK
    # ========================================================

    ocr_risk = (
        (1.0 - ocr_confidence)
        * OCR_WEIGHT
    )

    # ========================================================
    # IMAGE QUALITY RISK
    # ========================================================

    image_risk = (
        (1.0 - image_quality)
        * IMAGE_WEIGHT
    )

    # ========================================================
    # CONSISTENCY RISK
    # ========================================================

    consistency_risk = (
        (1.0 - consistency_score)
        * CONSISTENCY_WEIGHT
    )

    # ========================================================
    # FORGERY RISK
    # ========================================================

    forgery_risk = (
        forgery_score
        * FORGERY_WEIGHT
    )

    # ========================================================
    # FACE RISK
    # ========================================================

    face_risk = 0.0

    if (
        face_similarity is not None
        and face_signal == "not_supportive"
    ):
        # Strong mismatch signal.
        face_risk = FACE_WEIGHT

    elif (
        face_similarity is not None
        and face_signal == "inconclusive"
    ):
        # Moderate uncertainty.
        face_risk = FACE_WEIGHT * 0.50

    elif (
        face_similarity is not None
        and face_signal == "supportive"
    ):
        # Supportive result adds no risk.
        face_risk = 0.0

    # Face unavailable does not penalize the document.
    else:
        face_risk = 0.0

    # ========================================================
    # TOTAL RISK
    # ========================================================

    raw_risk = (
        ocr_risk
        + image_risk
        + consistency_risk
        + forgery_risk
        + face_risk
    )

    risk_score = round(
        min(
            raw_risk,
            100.0,
        )
    )

    # ========================================================
    # RISK LEVEL
    # ========================================================

    if risk_score >= 70:
        risk_level = "high"

    elif risk_score >= 40:
        risk_level = "medium"

    else:
        risk_level = "low"

    # ========================================================
    # REASONS
    # ========================================================

    reasons = []

    if ocr_confidence < 0.70:

        reasons.append(
            "Low OCR confidence reduces "
            "text reliability."
        )

    elif ocr_confidence < 0.85:

        reasons.append(
            "Moderate OCR confidence detected."
        )

    # --------------------------------------------------------

    if image_quality < 0.60:

        reasons.append(
            "Image quality is poor and may "
            "affect screening reliability."
        )

    elif image_quality < 0.80:

        reasons.append(
            "Image quality is moderate."
        )

    # --------------------------------------------------------

    if consistency_score < 0.70:

        reasons.append(
            "Multiple document fields failed "
            "consistency checks."
        )

    elif consistency_score < 0.85:

        reasons.append(
            "Some document fields require "
            "additional verification."
        )

    # --------------------------------------------------------

    if forgery_score >= 0.70:

        reasons.append(
            "Strong visual tampering indicators "
            "were detected."
        )

    elif forgery_score >= 0.40:

        reasons.append(
            "Potential visual tampering indicators "
            "were detected."
        )

    # --------------------------------------------------------

    if (
        face_similarity is not None
        and face_signal == "not_supportive"
    ):

        reasons.append(
            "Face similarity was not supportive "
            "and requires officer verification."
        )

    elif (
        face_similarity is not None
        and face_signal == "inconclusive"
    ):

        reasons.append(
            "Face similarity was inconclusive "
            "and requires additional verification."
        )

    elif (
        face_similarity is not None
        and face_signal == "supportive"
    ):

        reasons.append(
            "Face similarity produced a supportive "
            "screening signal."
        )

    # --------------------------------------------------------

    if not reasons:

        reasons.append(
            "No major automated risk indicators detected."
        )

    # ========================================================
    # COMPONENT DETAILS
    # ========================================================

    components = {

        "ocr": {
            "risk_contribution": round(
                ocr_risk,
                2,
            ),
            "weight": OCR_WEIGHT,
            "input_score": round(
                ocr_confidence,
                2,
            ),
        },

        "image_quality": {
            "risk_contribution": round(
                image_risk,
                2,
            ),
            "weight": IMAGE_WEIGHT,
            "input_score": round(
                image_quality,
                2,
            ),
        },

        "consistency": {
            "risk_contribution": round(
                consistency_risk,
                2,
            ),
            "weight": CONSISTENCY_WEIGHT,
            "input_score": round(
                consistency_score,
                2,
            ),
        },

        "forgery": {
            "risk_contribution": round(
                forgery_risk,
                2,
            ),
            "weight": FORGERY_WEIGHT,
            "input_score": round(
                forgery_score,
                2,
            ),
        },

        "face": {
            "risk_contribution": round(
                face_risk,
                2,
            ),
            "weight": FACE_WEIGHT,
            "input_score": (
                round(
                    face_similarity,
                    4,
                )
                if face_similarity is not None
                else None
            ),
            "signal": face_signal,
        },
    }

    # ========================================================
    # COMPONENT REASONS
    # ========================================================

    component_reasons = {
        "ocr": (
            "Risk is based on OCR confidence."
        ),
        "image_quality": (
            "Risk is based on image quality."
        ),
        "consistency": (
            "Risk is based on document field "
            "consistency checks."
        ),
        "forgery": (
            "Risk is based on visual forgery "
            "screening indicators."
        ),
        "face": (
            "Optional risk signal based on "
            "reference/document face similarity."
        ),
    }

    # ========================================================
    # SUMMARY
    # ========================================================

    summary = (
        f"Overall risk score is "
        f"{risk_score}/100 with "
        f"{risk_level} risk classification."
    )

    # ========================================================
    # RETURN RESULT
    # ========================================================

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,

        "components": components,

        "reasons": reasons,

        "component_reasons": component_reasons,

        "summary": summary,

        "face": {
            "similarity_score": face_similarity,
            "signal": face_signal,
            "risk_contribution": round(
                face_risk,
                2,
            ),
        },
    }