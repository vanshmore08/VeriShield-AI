import os
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageEnhance


# ============================================================
# ELA ANALYSIS
# ============================================================

def calculate_ela_score(file_path: str):
    """
    Perform a basic Error Level Analysis (ELA).

    ELA is used only as a screening signal.
    It does NOT prove that a document is fake.
    """

    temp_path = None

    try:
        original = Image.open(
            file_path
        ).convert("RGB")

        temp_path = (
            file_path +
            ".ela_temp.jpg"
        )

        original.save(
            temp_path,
            "JPEG",
            quality=90
        )

        recompressed = Image.open(
            temp_path
        ).convert("RGB")

        difference = ImageChops.difference(
            original,
            recompressed
        )

        extrema = difference.getextrema()

        max_difference = max(
            channel_max
            for _, channel_max in extrema
        )

        if max_difference == 0:
            ela_score = 0.0

        else:
            enhanced = ImageEnhance.Brightness(
                difference
            ).enhance(10)

            ela_array = np.array(
                enhanced
            )

            mean_difference = float(
                np.mean(ela_array)
            )

            ela_score = min(
                mean_difference / 100.0,
                1.0
            )

        return round(
            ela_score,
            2
        )

    except Exception:
        return 0.0

    finally:
        if temp_path and os.path.exists(
            temp_path
        ):
            try:
                os.remove(temp_path)
            except Exception:
                pass


# ============================================================
# SUSPICIOUS REGION DETECTION
# ============================================================

def detect_suspicious_regions(
    image,
    max_regions=5
):
    """
    Identify visually unusual image regions
    using edge and local-noise signals.

    This is an explainability/localization signal
    for officer review.

    It does NOT establish document tampering.
    """

    try:
        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        # ----------------------------------------------------
        # LOCAL NOISE
        # ----------------------------------------------------

        blurred = cv2.GaussianBlur(
            gray,
            (5, 5),
            0
        )

        noise = cv2.absdiff(
            gray,
            blurred
        )

        # ----------------------------------------------------
        # EDGE MAP
        # ----------------------------------------------------

        edges = cv2.Canny(
            gray,
            100,
            200
        )

        # ----------------------------------------------------
        # COMBINE SIGNALS
        # ----------------------------------------------------

        noise_threshold = float(
            np.mean(noise)
            + 2.0 * np.std(noise)
        )

        noise_mask = np.where(
            noise > noise_threshold,
            255,
            0
        ).astype(np.uint8)

        combined = cv2.bitwise_or(
            noise_mask,
            edges
        )

        # ----------------------------------------------------
        # CLEAN MASK
        # ----------------------------------------------------

        kernel = np.ones(
            (5, 5),
            np.uint8
        )

        combined = cv2.morphologyEx(
            combined,
            cv2.MORPH_CLOSE,
            kernel
        )

        combined = cv2.morphologyEx(
            combined,
            cv2.MORPH_OPEN,
            kernel
        )

        # ----------------------------------------------------
        # FIND REGIONS
        # ----------------------------------------------------

        contours, _ = cv2.findContours(
            combined,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        height, width = gray.shape

        image_area = (
            width * height
        )

        regions = []

        for contour in contours:

            x, y, w, h = cv2.boundingRect(
                contour
            )

            area = w * h

            # Ignore extremely tiny noise regions.
            if area < image_area * 0.002:
                continue

            # Ignore giant region covering most
            # of the image.
            if area > image_area * 0.60:
                continue

            region_area_ratio = (
                area / image_area
            )

            # Local noise score.
            roi_noise = noise[
                y:y + h,
                x:x + w
            ]

            if roi_noise.size == 0:
                continue

            local_noise = float(
                np.mean(roi_noise)
            )

            # Edge density.
            roi_edges = edges[
                y:y + h,
                x:x + w
            ]

            if roi_edges.size == 0:
                continue

            local_edge_ratio = (
                np.count_nonzero(
                    roi_edges
                )
                / roi_edges.size
            )

            # ------------------------------------------------
            # REGION SUSPICION SCORE
            # ------------------------------------------------

            noise_component = min(
                local_noise / 25.0,
                1.0
            )

            edge_component = min(
                local_edge_ratio / 0.30,
                1.0
            )

            size_component = min(
                region_area_ratio / 0.10,
                1.0
            )

            region_score = (
                noise_component * 0.45
                + edge_component * 0.40
                + size_component * 0.15
            )

            region_score = min(
                max(region_score, 0.0),
                1.0
            )

            regions.append(
                {
                    "x": int(x),
                    "y": int(y),
                    "width": int(w),
                    "height": int(h),
                    "score": round(
                        region_score,
                        2
                    ),
                }
            )

        # ----------------------------------------------------
        # SORT BY SUSPICION
        # ----------------------------------------------------

        regions.sort(
            key=lambda region:
            region["score"],
            reverse=True
        )

        return regions[:max_regions]

    except Exception:
        return []


# ============================================================
# MAIN FORGERY DETECTION
# ============================================================

def detect_forgery(file_path: str):
    """
    Multi-signal computer-vision based
    document tampering screening.

    Higher forgery score = more suspicious.

    The system provides indicators and suspicious
    regions for first-level screening.

    AI ASSISTS. OFFICER DECIDES.
    """

    image = cv2.imread(
        file_path
    )

    if image is None:

        return {
            "success": False,
            "forgery_score": 0.0,
            "risk_level": "unknown",
            "indicators": [],
            "suspicious_regions": [],
            "reason": "Unable to read image.",
        }

    indicators = []

    height, width = image.shape[:2]

    # ========================================================
    # RESOLUTION
    # ========================================================

    resolution_indicator = 0.0

    if width < 600 or height < 400:

        resolution_indicator = 0.10

        indicators.append(
            "Image resolution is relatively low."
        )

    # ========================================================
    # GRAYSCALE
    # ========================================================

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # ========================================================
    # EDGE ANALYSIS
    # ========================================================

    edges = cv2.Canny(
        gray,
        100,
        200
    )

    edge_ratio = (
        np.count_nonzero(edges)
        / edges.size
    )

    edge_indicator = 0.0

    if edge_ratio > 0.20:

        edge_indicator = 0.20

        indicators.append(
            "Unusually high edge density detected."
        )

    # ========================================================
    # NOISE ANALYSIS
    # ========================================================

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    noise = cv2.absdiff(
        gray,
        blurred
    )

    noise_score = float(
        np.mean(noise)
    )

    noise_indicator = 0.0

    if noise_score > 18:

        noise_indicator = 0.20

        indicators.append(
            "Unusual local noise pattern detected."
        )

    # ========================================================
    # COMPRESSION ANALYSIS
    # ========================================================

    compression_indicator = 0.0

    if file_path.lower().endswith(
        (".jpg", ".jpeg")
    ):

        success, encoded = cv2.imencode(
            ".jpg",
            image,
            [
                int(
                    cv2.IMWRITE_JPEG_QUALITY
                ),
                90,
            ]
        )

        if success:

            try:
                original_size = max(
                    1,
                    os.path.getsize(
                        file_path
                    )
                )

            except Exception:
                original_size = 1

            recompressed_size = len(
                encoded
            )

            size_ratio = (
                recompressed_size
                / original_size
            )

            if size_ratio < 0.60:

                compression_indicator = 0.20

                indicators.append(
                    "Compression characteristics "
                    "appear unusual."
                )

    # ========================================================
    # ELA
    # ========================================================

    ela_score = 0.0
    ela_indicator = 0.0

    # Run ELA on supported image/PDF-rendered
    # image files.
    if file_path.lower().endswith(
        (
            ".jpg",
            ".jpeg",
            ".png",
        )
    ):

        ela_score = calculate_ela_score(
            file_path
        )

        if ela_score >= 0.70:

            ela_indicator = 0.30

            indicators.append(
                "ELA analysis shows strong "
                "compression-level variation."
            )

        elif ela_score >= 0.40:

            ela_indicator = 0.15

            indicators.append(
                "ELA analysis shows moderate "
                "compression-level variation."
            )

    # ========================================================
    # SUSPICIOUS REGIONS
    # ========================================================

    suspicious_regions = (
        detect_suspicious_regions(
            image
        )
    )

    if suspicious_regions:

        high_attention_regions = [
            region
            for region in suspicious_regions
            if region["score"] >= 0.60
        ]

        if high_attention_regions:

            indicators.append(
                f"{len(high_attention_regions)} "
                "visually unusual region(s) "
                "identified for officer review."
            )

        else:

            indicators.append(
                f"{len(suspicious_regions)} "
                "region(s) identified for "
                "visual attention."
            )

    # ========================================================
    # FINAL FORGERY SCORE
    # ========================================================

    forgery_score = (
        resolution_indicator
        + edge_indicator
        + noise_indicator
        + compression_indicator
        + ela_indicator
    )

    forgery_score = min(
        round(
            forgery_score,
            2
        ),
        1.0
    )

    # ========================================================
    # RISK LEVEL
    # ========================================================

    if forgery_score >= 0.70:

        risk_level = "high"

    elif forgery_score >= 0.40:

        risk_level = "medium"

    else:

        risk_level = "low"

    # ========================================================
    # DEFAULT INDICATOR
    # ========================================================

    if not indicators:

        indicators.append(
            "No strong visual tampering "
            "indicators detected."
        )

    # ========================================================
    # RESULT
    # ========================================================

    return {

        "success": True,

        "forgery_score": forgery_score,

        "risk_level": risk_level,

        "indicators": indicators,

        "suspicious_regions": (
            suspicious_regions
        ),

        "edge_ratio": round(
            edge_ratio,
            4
        ),

        "noise_score": round(
            noise_score,
            2
        ),

        "ela_score": ela_score,

        "resolution": {
            "width": width,
            "height": height,
        },

        "reason": (
            "Multi-signal computer-vision "
            "forgery screening completed. "
            "Suspicious regions are provided "
            "as visual attention signals only."
        ),
    }