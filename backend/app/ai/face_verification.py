import os
from typing import Any

import cv2
import numpy as np


# ============================================================
# PATH CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(__file__)
    )
)

DETECTOR_MODEL = os.path.join(
    BASE_DIR,
    "models",
    "face",
    "face_detection_yunet_2023mar.onnx",
)

RECOGNITION_MODEL = os.path.join(
    BASE_DIR,
    "models",
    "face",
    "face_recognition_sface_2021dec.onnx",
)


# ============================================================
# DETECTION SETTINGS
# ============================================================

# Lower threshold works better with normal phone photographs.
DETECTION_SCORE_THRESHOLD = 0.50

# Non-maximum suppression threshold.
NMS_THRESHOLD = 0.30

# Maximum number of detections.
TOP_K = 5000

# Large images are resized before face detection.
MAX_DETECTION_SIDE = 800


# ============================================================
# MODEL LOADERS
# ============================================================

def _create_detector(
    image_width: int,
    image_height: int,
):
    """
    Create the YuNet face detector.
    """

    if not os.path.exists(DETECTOR_MODEL):
        raise FileNotFoundError(
            f"YuNet model not found: {DETECTOR_MODEL}"
        )

    detector = cv2.FaceDetectorYN.create(
        DETECTOR_MODEL,
        "",
        (image_width, image_height),
        DETECTION_SCORE_THRESHOLD,
        NMS_THRESHOLD,
        TOP_K,
    )

    return detector


def _create_recognizer():
    """
    Create the SFace face-recognition model.
    """

    if not os.path.exists(RECOGNITION_MODEL):
        raise FileNotFoundError(
            f"SFace model not found: {RECOGNITION_MODEL}"
        )

    recognizer = cv2.FaceRecognizerSF.create(
        RECOGNITION_MODEL,
        "",
    )

    return recognizer


# ============================================================
# IMAGE RESIZING
# ============================================================

def _resize_for_detection(
    image: np.ndarray,
) -> tuple[np.ndarray, float]:
    """
    Resize large photographs before YuNet detection.

    Returns:
        resized_image
        scale factor
    """

    height, width = image.shape[:2]

    longest_side = max(width, height)

    # No resize required.
    if longest_side <= MAX_DETECTION_SIDE:
        return image, 1.0

    scale = MAX_DETECTION_SIDE / float(longest_side)

    new_width = max(
        1,
        int(round(width * scale)),
    )

    new_height = max(
        1,
        int(round(height * scale)),
    )

    resized = cv2.resize(
        image,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA,
    )

    return resized, scale


# ============================================================
# FACE COORDINATE SCALING
# ============================================================

def _scale_face_detection(
    detection: np.ndarray,
    scale: float,
) -> np.ndarray:
    """
    Convert YuNet detection coordinates from resized
    image coordinates back to original image coordinates.

    YuNet output:

        0  = x
        1  = y
        2  = width
        3  = height

        4-5   = right eye
        6-7   = left eye
        8-9   = nose
        10-11 = right mouth
        12-13 = left mouth

        14 = confidence
    """

    scaled = detection.astype(np.float32).copy()

    if scale == 1.0:
        return scaled

    # Bounding box.
    scaled[0:4] /= scale

    # Facial landmarks.
    landmark_indices = [
        (4, 5),
        (6, 7),
        (8, 9),
        (10, 11),
        (12, 13),
    ]

    for x_index, y_index in landmark_indices:
        scaled[x_index] /= scale
        scaled[y_index] /= scale

    return scaled


# ============================================================
# FACE DETECTION
# ============================================================

def detect_faces(
    image: np.ndarray,
) -> list[dict[str, Any]]:
    """
    Detect faces using YuNet.

    Returns a list containing:
        x
        y
        width
        height
        confidence
        landmarks
        internal YuNet detection data
    """

    if image is None or image.size == 0:
        return []

    original_height, original_width = image.shape[:2]

    # Resize large photographs.
    detection_image, scale = _resize_for_detection(
        image
    )

    detection_height, detection_width = (
        detection_image.shape[:2]
    )

    # Create detector.
    detector = _create_detector(
        detection_width,
        detection_height,
    )

    detector.setInputSize(
        (
            detection_width,
            detection_height,
        )
    )

    # Run detection.
    _, faces = detector.detect(
        detection_image
    )

    if faces is None or len(faces) == 0:
        return []

    detected_faces = []

    for face in faces:
        # Convert coordinates back to original image.
        scaled_face = _scale_face_detection(
            face,
            scale,
        )

        # Bounding box.
        x = int(
            round(
                float(
                    scaled_face[0]
                )
            )
        )

        y = int(
            round(
                float(
                    scaled_face[1]
                )
            )
        )

        width = int(
            round(
                float(
                    scaled_face[2]
                )
            )
        )

        height = int(
            round(
                float(
                    scaled_face[3]
                )
            )
        )

        # Keep coordinates inside image.
        x = max(
            0,
            min(
                x,
                original_width - 1,
            )
        )

        y = max(
            0,
            min(
                y,
                original_height - 1,
            )
        )

        width = max(
            1,
            min(
                width,
                original_width - x,
            )
        )

        height = max(
            1,
            min(
                height,
                original_height - y,
            )
        )

        confidence = float(
            scaled_face[14]
        )

        detected_faces.append(
            {
                "x": x,
                "y": y,
                "width": width,
                "height": height,
                "confidence": round(
                    confidence,
                    4,
                ),
                "landmarks": [
                    {
                        "x": round(
                            float(
                                scaled_face[4]
                            ),
                            2,
                        ),
                        "y": round(
                            float(
                                scaled_face[5]
                            ),
                            2,
                        ),
                    },
                    {
                        "x": round(
                            float(
                                scaled_face[6]
                            ),
                            2,
                        ),
                        "y": round(
                            float(
                                scaled_face[7]
                            ),
                            2,
                        ),
                    },
                    {
                        "x": round(
                            float(
                                scaled_face[8]
                            ),
                            2,
                        ),
                        "y": round(
                            float(
                                scaled_face[9]
                            ),
                            2,
                        ),
                    },
                    {
                        "x": round(
                            float(
                                scaled_face[10]
                            ),
                            2,
                        ),
                        "y": round(
                            float(
                                scaled_face[11]
                            ),
                            2,
                        ),
                    },
                    {
                        "x": round(
                            float(
                                scaled_face[12]
                            ),
                            2,
                        ),
                        "y": round(
                            float(
                                scaled_face[13]
                            ),
                            2,
                        ),
                    },
                ],

                # Internal detection data required
                # by SFace alignCrop().
                "_yu_net_detection": (
                    scaled_face.tolist()
                ),
            }
        )

    return detected_faces


# ============================================================
# FACE SELECTION
# ============================================================

def _get_largest_face(
    faces: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """
    Select the largest detected face.

    Useful when a photo contains multiple faces.
    """

    if not faces:
        return None

    return max(
        faces,
        key=lambda face:
        face["width"] * face["height"],
    )


# ============================================================
# FEATURE EXTRACTION
# ============================================================

def extract_face_feature(
    image: np.ndarray,
    face_info: dict[str, Any],
) -> np.ndarray:
    """
    Align detected face and extract SFace feature vector.
    """

    recognizer = _create_recognizer()

    detection = np.array(
        face_info["_yu_net_detection"],
        dtype=np.float32,
    )

    # SFace expects the original image and
    # complete YuNet detection data.
    aligned_face = recognizer.alignCrop(
        image,
        detection,
    )

    feature = recognizer.feature(
        aligned_face,
    )

    return feature


# ============================================================
# FACE COMPARISON
# ============================================================

def compare_faces(
    reference_image_path: str,
    document_image_path: str,
) -> dict[str, Any]:
    """
    Compare one reference image against a document image.

    The returned score is an assistance signal only.
    It does not establish identity by itself.
    """

    # --------------------------------------------------------
    # Validate paths.
    # --------------------------------------------------------

    if not os.path.exists(
        reference_image_path
    ):
        return {
            "success": False,
            "reason": "Reference image not found.",
        }

    if not os.path.exists(
        document_image_path
    ):
        return {
            "success": False,
            "reason": "Document image not found.",
        }

    # --------------------------------------------------------
    # Load images.
    # --------------------------------------------------------

    reference_image = cv2.imread(
        reference_image_path
    )

    document_image = cv2.imread(
        document_image_path
    )

    if reference_image is None:
        return {
            "success": False,
            "reason": (
                "Reference image could not be read."
            ),
        }

    if document_image is None:
        return {
            "success": False,
            "reason": (
                "Document image could not be read."
            ),
        }

    try:

        # ----------------------------------------------------
        # Detect reference faces.
        # ----------------------------------------------------

        reference_faces = detect_faces(
            reference_image
        )

        # ----------------------------------------------------
        # Detect document faces.
        # ----------------------------------------------------

        document_faces = detect_faces(
            document_image
        )

        # ----------------------------------------------------
        # No reference face.
        # ----------------------------------------------------

        if len(reference_faces) == 0:
            return {
                "success": True,
                "reference_face_detected": False,
                "document_face_detected": (
                    len(document_faces) > 0
                ),
                "reference_face_count": 0,
                "document_face_count": len(
                    document_faces
                ),
                "similarity_score": None,
                "verification_signal": "unavailable",
                "reason": (
                    "No face detected in the "
                    "reference image."
                ),
            }

        # ----------------------------------------------------
        # No document face.
        # ----------------------------------------------------

        if len(document_faces) == 0:
            return {
                "success": True,
                "reference_face_detected": True,
                "document_face_detected": False,
                "reference_face_count": len(
                    reference_faces
                ),
                "document_face_count": 0,
                "similarity_score": None,
                "verification_signal": "unavailable",
                "reason": (
                    "No face detected in the "
                    "document image."
                ),
            }

        # ----------------------------------------------------
        # Select primary face.
        # ----------------------------------------------------

        reference_face = _get_largest_face(
            reference_faces
        )

        document_face = _get_largest_face(
            document_faces
        )

        # ----------------------------------------------------
        # Extract SFace features.
        # ----------------------------------------------------

        reference_feature = extract_face_feature(
            reference_image,
            reference_face,
        )

        document_feature = extract_face_feature(
            document_image,
            document_face,
        )

        # ----------------------------------------------------
        # Compare features using cosine similarity.
        # ----------------------------------------------------

        recognizer = _create_recognizer()

        cosine_score = recognizer.match(
            reference_feature,
            document_feature,
            cv2.FaceRecognizerSF_FR_COSINE,
        )

        similarity_score = round(
            float(cosine_score),
            4,
        )

        # ----------------------------------------------------
        # Convert score to screening signal.
        # ----------------------------------------------------

        if similarity_score >= 0.50:
            verification_signal = "supportive"

        elif similarity_score >= 0.35:
            verification_signal = "inconclusive"

        else:
            verification_signal = "not_supportive"

        # ----------------------------------------------------
        # Final response.
        # ----------------------------------------------------

        return {
            "success": True,

            "reference_face_detected": True,
            "document_face_detected": True,

            "reference_face_count": len(
                reference_faces
            ),
            "document_face_count": len(
                document_faces
            ),

            "reference_face": reference_face,
            "document_face": document_face,

            "similarity_score": similarity_score,

            "verification_signal": (
                verification_signal
            ),

            "reason": (
                "Face similarity computed successfully. "
                "This is an officer-assistance signal "
                "and does not establish identity by itself."
            ),
        }

    except Exception as exc:

        return {
            "success": False,
            "reason": (
                f"Face verification failed: {str(exc)}"
            ),
        }