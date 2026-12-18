import os
import tempfile
import pypdfium2 as pdfium

from app.ai.ocr_engine import extract_text
from app.ai.image_quality import analyze_image_quality
from app.ai.forgery_detector import detect_forgery


def process_pdf(file_path: str):
    """
    Process a PDF page-by-page using PDFium.

    Each page is rendered to an image and passed through:
    - OCR
    - Image quality analysis
    - Forgery screening

    AI ASSISTS. OFFICER DECIDES.
    """

    temp_files = []
    pdf = None

    try:
        pdf = pdfium.PdfDocument(file_path)
        page_count = len(pdf)

        if page_count == 0:
            return {
                "success": False,
                "page_count": 0,
                "text": [],
                "text_count": 0,
                "confidence": 0.0,
                "image_quality": 0.0,
                "forgery_score": 0.0,
                "forgery_indicators": [],
                "pages": [],
                "reason": "PDF contains no pages.",
            }

        all_text = []
        confidence_scores = []
        quality_scores = []
        forgery_scores = []
        all_forgery_indicators = []
        page_results = []

        for page_index in range(page_count):

            page = pdf[page_index]

            # Render PDF page to image
            bitmap = page.render(scale=200 / 72)

            pil_image = bitmap.to_pil()

            temp_file = tempfile.NamedTemporaryFile(
                suffix=".png",
                delete=False,
            )

            temp_path = temp_file.name
            temp_file.close()

            pil_image.save(temp_path)
            temp_files.append(temp_path)

            # OCR
            ocr_result = extract_text(temp_path)

            page_text = ocr_result.get("text", [])

            page_confidence = float(
                ocr_result.get("confidence", 0.0)
            )

            all_text.extend(page_text)

            if page_confidence > 0:
                confidence_scores.append(page_confidence)

            # Image quality
            quality_result = analyze_image_quality(temp_path)

            if quality_result.get("success"):
                quality_score = float(
                    quality_result.get("quality_score", 0.0)
                )
            else:
                quality_score = 0.0

            quality_scores.append(quality_score)

            # Forgery screening
            forgery_result = detect_forgery(temp_path)

            if forgery_result.get("success"):
                page_forgery_score = float(
                    forgery_result.get("forgery_score", 0.0)
                )

                indicators = forgery_result.get("indicators", [])

                suspicious_regions = forgery_result.get(
                    "suspicious_regions", []
                )
            else:
                page_forgery_score = 0.0
                indicators = []
                suspicious_regions = []

            forgery_scores.append(page_forgery_score)

            for indicator in indicators:
                all_forgery_indicators.append(
                    f"Page {page_index + 1}: {indicator}"
                )

            # Page result
            page_results.append({
                "page": page_index + 1,
                "ocr_confidence": page_confidence,
                "text_count": len(page_text),
                "text": page_text,
                "image_quality": quality_score,
                "forgery_score": page_forgery_score,
                "forgery_indicators": indicators,
                "suspicious_regions": suspicious_regions,
            })

            page.close()

        # Overall scores
        average_confidence = (
            sum(confidence_scores) / len(confidence_scores)
            if confidence_scores else 0.0
        )

        overall_quality = (
            min(quality_scores) if quality_scores else 0.0
        )

        overall_forgery = (
            max(forgery_scores) if forgery_scores else 0.0
        )

        if not all_forgery_indicators:
            all_forgery_indicators.append(
                "No strong visual tampering indicators detected."
            )

        return {
            "success": True,
            "page_count": page_count,
            "text": all_text,
            "text_count": len(all_text),
            "confidence": round(average_confidence, 2),
            "image_quality": round(overall_quality, 2),
            "forgery_score": round(overall_forgery, 2),
            "forgery_indicators": all_forgery_indicators,
            "pages": page_results,
            "reason": (
                "PDF processed page-by-page using PDFium, "
                "OCR, image-quality and forgery screening."
            ),
        }

    except Exception as e:
        return {
            "success": False,
            "page_count": 0,
            "text": [],
            "text_count": 0,
            "confidence": 0.0,
            "image_quality": 0.0,
            "forgery_score": 0.0,
            "forgery_indicators": [],
            "pages": [],
            "reason": f"PDF processing failed: {str(e)}",
        }

    finally:

        if pdf is not None:
            pdf.close()

        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception:
                pass