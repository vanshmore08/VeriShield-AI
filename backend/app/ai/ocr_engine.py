import subprocess
import csv
import io

from PIL import Image


TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text(file_path: str):
    """
    Extract text from an image using Tesseract OCR directly.
    """

    try:
        image = Image.open(file_path).convert("RGB")

        # Encode image as PNG for Tesseract stdin
        image_buffer = io.BytesIO()
        image.save(image_buffer, format="PNG")

        process = subprocess.run(
            [
                TESSERACT_PATH,
                "stdin",
                "stdout",
                "-l", "eng",
                "--psm", "6",
                "tsv",
            ],
            input=image_buffer.getvalue(),
            capture_output=True,
            timeout=120,
        )

        if process.returncode != 0:
            error = process.stderr.decode(
                "utf-8", errors="replace"
            )
            raise RuntimeError(error.strip())

        output = process.stdout.decode(
            "utf-8-sig", errors="replace"
        )

        reader = csv.DictReader(
            io.StringIO(output),
            delimiter="\t",
        )

        all_text = []
        confidence_scores = []

        for row in reader:
            text = (row.get("text") or "").strip()
            score = row.get("conf", "-1")

            if text:
                all_text.append(text)

            try:
                confidence = float(score)
                if confidence >= 0:
                    confidence_scores.append(confidence / 100.0)
            except (ValueError, TypeError):
                continue

        average_confidence = (
            sum(confidence_scores) / len(confidence_scores)
            if confidence_scores else 0.0
        )

        return {
            "success": True,
            "text": all_text,
            "text_count": len(all_text),
            "confidence": round(average_confidence, 2),
            "reason": "OCR completed successfully using Tesseract.",
        }

    except Exception as e:
        return {
            "success": False,
            "text": [],
            "text_count": 0,
            "confidence": 0.0,
            "reason": f"OCR failed: {str(e)}",
        }