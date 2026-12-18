import cv2


def analyze_image_quality(file_path: str):
    image = cv2.imread(file_path)

    if image is None:
        return {
            "success": False,
            "quality_score": 0.0,
            "blur_score": 0.0,
            "brightness": 0.0,
            "reason": "Unable to read image.",
        }

    # Resolution
    height, width = image.shape[:2]
    resolution_score = min((width * height) / (1920 * 1080), 1.0)

    # Blur detection
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    # Normalize blur score
    blur_quality = min(blur_score / 500.0, 1.0)

    # Brightness
    brightness = gray.mean()

    if 70 <= brightness <= 190:
        brightness_quality = 1.0
    elif 40 <= brightness < 70 or 190 < brightness <= 220:
        brightness_quality = 0.7
    else:
        brightness_quality = 0.4

    # Overall quality
    quality_score = (
        resolution_score * 0.3
        + blur_quality * 0.4
        + brightness_quality * 0.3
    )

    quality_score = round(
        min(quality_score, 1.0),
        2
    )

    return {
        "success": True,
        "quality_score": quality_score,
        "blur_score": round(blur_score, 2),
        "brightness": round(float(brightness), 2),
        "resolution": {
            "width": width,
            "height": height,
        },
        "reason": "Image quality analysis completed.",
    }