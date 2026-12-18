import os
import re
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def _safe(value, default="N/A"):
    if value is None:
        return default

    if isinstance(value, str) and not value.strip():
        return default

    return str(value)


def _risk_color(risk_level):
    if risk_level == "high":
        return colors.HexColor("#d93025")

    if risk_level == "medium":
        return colors.HexColor("#f29900")

    return colors.HexColor("#188038")


def _create_fields_table(fields):
    """Create a formatted table for extracted document fields."""

    field_rows = [["Field", "Value"]]

    for key, value in fields.items():
        field_rows.append([
            key.replace("_", " ").title(),
            _safe(value, "Not detected"),
        ])

    fields_table = Table(
        field_rows,
        colWidths=[55 * mm, 110 * mm],
    )

    fields_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#eeeeee")),
            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1),
             0.5, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )

    return fields_table


def generate_screening_report(
    output_path: str,
    document: dict,
    screening: dict,
    face_result: dict | None = None,
    officer_decision: str | None = None,
    reviewer: str | None = None,
):
    """
    Generate a VeriShield AI officer screening report.

    The report is an informational screening record.
    It does not establish document authenticity or identity.
    """

    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="VeriShield AI Screening Report",
        author="VeriShield AI",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=22,
        leading=26,
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        spaceBefore=12,
        spaceAfter=8,
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        spaceAfter=5,
    )

    small_style = ParagraphStyle(
        "ReportSmall",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.grey,
    )

    notice_style = ParagraphStyle(
        "Notice",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=4,
    )

    story = []

    # ========================================================
    # HEADER
    # ========================================================

    story.append(
        Paragraph("VERISHIELD AI", title_style)
    )

    story.append(
        Paragraph("Officer Screening Report", subtitle_style)
    )

    story.append(
        Paragraph(
            "<b>AI ASSISTS - OFFICER DECIDES</b>",
            subtitle_style,
        )
    )

    # ========================================================
    # DOCUMENT INFORMATION
    # ========================================================

    story.append(
        Paragraph(
            "1. Document Information",
            heading_style,
        )
    )

    document_rows = [
        ["Document Name", _safe(document.get("original_filename"))],
        ["Document ID", _safe(document.get("document_id"))],
        ["Processing Type", _safe(screening.get("processing_type"))],
        [
            "Generated At",
            datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        ],
    ]

    document_table = Table(
        document_rows,
        colWidths=[52 * mm, 115 * mm],
    )

    document_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#eeeeee")),
            ("GRID", (0, 0), (-1, -1),
             0.5, colors.HexColor("#cccccc")),
            ("FONTNAME", (0, 0), (0, -1),
             "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ])
    )

    story.append(document_table)
    story.append(Spacer(1, 8))

    # ========================================================
    # OVERALL RISK
    # ========================================================

    risk_score = screening.get("risk_score", 0)

    risk_level = screening.get(
        "risk_level",
        "unknown",
    )

    story.append(
        Paragraph(
            "2. Overall Screening Risk",
            heading_style,
        )
    )

    risk_table = Table(
        [
            ["Risk Score", "Risk Level"],
            [
                f"{_safe(risk_score)}/100",
                _safe(risk_level).upper(),
            ],
        ],
        colWidths=[83 * mm, 83 * mm],
    )

    risk_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#eeeeee")),
            ("BACKGROUND", (0, 1), (-1, 1),
             _risk_color(risk_level)),
            ("TEXTCOLOR", (0, 1), (-1, 1), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1),
             0.5, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ])
    )

    story.append(risk_table)

    # ========================================================
    # RISK BREAKDOWN
    # ========================================================

    story.append(
        Paragraph(
            "3. Risk Breakdown",
            heading_style,
        )
    )

    components = screening.get(
        "risk_analysis",
        {},
    ).get(
        "components",
        {},
    )

    risk_rows = [
        ["Signal", "Contribution", "Weight"]
    ]

    for name, component in components.items():

        readable_name = name.replace("_", " ").title()

        risk_rows.append([
            readable_name,
            _safe(component.get("risk_contribution")),
            f"{_safe(component.get('weight'))}%",
        ])

    risk_breakdown_table = Table(
        risk_rows,
        colWidths=[80 * mm, 45 * mm, 40 * mm],
    )

    risk_breakdown_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#eeeeee")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1),
             0.5, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )

    story.append(risk_breakdown_table)

    # ========================================================
    # OCR ANALYSIS
    # ========================================================

    ocr = screening.get("ocr", {})

    story.append(
        Paragraph(
            "4. OCR Analysis",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>OCR Confidence:</b> "
            f"{_safe(ocr.get('confidence'))}",
            body_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Text Elements:</b> "
            f"{_safe(ocr.get('text_count'))}",
            body_style,
        )
    )

    ocr_text = ocr.get("text", [])

    if ocr_text:

        story.append(
            Paragraph(
                "<b>Detected Text</b>",
                body_style,
            )
        )

        if isinstance(ocr_text, (list, tuple)):

            detected_text = " ".join(
                str(token).strip()
                for token in ocr_text
                if token and str(token).strip()
            )

        else:
            detected_text = str(ocr_text)

        detected_text = re.sub(
            r"\s+([,.;:!?])",
            r"\1",
            detected_text,
        )

        detected_text = re.sub(
            r"\s+",
            " ",
            detected_text,
        ).strip()

        story.append(
            Paragraph(
                escape(detected_text),
                small_style,
            )
        )

    # ========================================================
    # EXTRACTED FIELDS - PAGE WISE
    # ========================================================

    story.append(
        Paragraph(
            "5. Extracted Fields",
            heading_style,
        )
    )

    page_fields = screening.get(
        "page_extracted_fields",
        [],
    )

    if page_fields:

        # Multi-page PDF: display fields separately for each page.

        for page_data in page_fields:

            page_number = page_data.get("page", "N/A")

            fields = page_data.get("fields", {})

            story.append(
                Paragraph(
                    f"<b>Page {escape(str(page_number))} - "
                    f"Extracted Fields</b>",
                    body_style,
                )
            )

            story.append(
                _create_fields_table(fields)
            )

            story.append(Spacer(1, 8))

    else:

        # Image or older record: use normal extracted_fields.

        fields = screening.get(
            "extracted_fields",
            {},
        )

        story.append(
            _create_fields_table(fields)
        )

    # ========================================================
    # CONSISTENCY ANALYSIS
    # ========================================================

    consistency = screening.get(
        "consistency",
        {},
    )

    story.append(
        Paragraph(
            "6. Consistency Analysis",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Score:</b> "
            f"{_safe(consistency.get('score'))}",
            body_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Checks Passed:</b> "
            f"{_safe(consistency.get('passed_checks'))}/"
            f"{_safe(consistency.get('total_checks'))}",
            body_style,
        )
    )

    issues = consistency.get("issues", [])

    if issues:

        story.append(
            Paragraph(
                "<b>Issues</b>",
                body_style,
            )
        )

        for issue in issues:

            story.append(
                Paragraph(
                    f"- {escape(_safe(issue))}",
                    small_style,
                )
            )

    # ========================================================
    # FORGERY AND TAMPERING ANALYSIS
    # ========================================================

    forgery = screening.get(
        "forgery",
        {},
    )

    story.append(
        Paragraph(
            "7. Forgery & Tampering Analysis",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Forgery Score:</b> "
            f"{_safe(forgery.get('score'))}",
            body_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Risk Level:</b> "
            f"{_safe(forgery.get('risk_level'))}",
            body_style,
        )
    )

    indicators = forgery.get("indicators", [])

    if indicators:

        story.append(
            Paragraph(
                "<b>Indicators</b>",
                body_style,
            )
        )

        for indicator in indicators:

            story.append(
                Paragraph(
                    f"- {escape(_safe(indicator))}",
                    small_style,
                )
            )

    suspicious_regions = forgery.get(
        "suspicious_regions",
        [],
    )

    if suspicious_regions:

        story.append(
            Paragraph(
                "<b>Suspicious Regions</b>",
                body_style,
            )
        )

        for index, region in enumerate(
            suspicious_regions,
            start=1,
        ):

            story.append(
                Paragraph(
                    f"Region {index}: "
                    f"X={_safe(region.get('x'))}, "
                    f"Y={_safe(region.get('y'))}, "
                    f"W={_safe(region.get('width'))}, "
                    f"H={_safe(region.get('height'))}, "
                    f"Score={_safe(region.get('score'))}",
                    small_style,
                )
            )

    # ========================================================
    # IMAGE QUALITY
    # ========================================================

    story.append(
        Paragraph(
            "8. Image Quality",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Quality Score:</b> "
            f"{_safe(screening.get('image_quality'))}",
            body_style,
        )
    )

    # ========================================================
    # FACE VERIFICATION
    # ========================================================

    story.append(
        Paragraph(
            "9. Face Verification",
            heading_style,
        )
    )

    if face_result:

        story.append(
            Paragraph(
                f"<b>Reference Face:</b> "
                f"{'Detected' if face_result.get('reference_face_detected') else 'Not Detected'}",
                body_style,
            )
        )

        story.append(
            Paragraph(
                f"<b>Document Face:</b> "
                f"{'Detected' if face_result.get('document_face_detected') else 'Not Detected'}",
                body_style,
            )
        )

        story.append(
            Paragraph(
                f"<b>Reference Face Count:</b> "
                f"{_safe(face_result.get('reference_face_count'))}",
                body_style,
            )
        )

        story.append(
            Paragraph(
                f"<b>Document Face Count:</b> "
                f"{_safe(face_result.get('document_face_count'))}",
                body_style,
            )
        )

        story.append(
            Paragraph(
                f"<b>Similarity Score:</b> "
                f"{_safe(face_result.get('similarity_score'))}",
                body_style,
            )
        )

        story.append(
            Paragraph(
                f"<b>Verification Signal:</b> "
                f"{_safe(face_result.get('verification_signal')).upper()}",
                body_style,
            )
        )

    else:

        story.append(
            Paragraph(
                "Face verification was not performed.",
                body_style,
            )
        )

    story.append(Spacer(1, 5))

    # ========================================================
    # AI SCREENING EXPLANATION
    # ========================================================

    story.append(
        Paragraph(
            "10. AI Screening Explanation",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            escape(
                _safe(screening.get("screening_reason"))
            ),
            body_style,
        )
    )

    # ========================================================
    # OFFICER DECISION
    # ========================================================

    story.append(
        Paragraph(
            "11. Officer Decision",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Decision:</b> "
            f"{escape(_safe(officer_decision, 'Not recorded').replace('_', ' ').upper())}",
            body_style,
        )
    )

    story.append(
        Paragraph(
            f"<b>Reviewer:</b> "
            f"{escape(_safe(reviewer, 'Not recorded'))}",
            body_style,
        )
    )

    # ========================================================
    # RESPONSIBLE AI NOTICE
    # ========================================================

    story.append(Spacer(1, 10))

    notice_table = Table(
        [
            [
                Paragraph(
                    "<b>AI ASSISTS - OFFICER DECIDES</b><br/>"
                    "Automated screening results are indicators "
                    "for authorized officer review. They do not "
                    "establish document authenticity or identity "
                    "by themselves.",
                    notice_style,
                )
            ]
        ],
        colWidths=[165 * mm],
    )

    notice_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1),
             colors.HexColor("#f3f4f6")),
            ("BOX", (0, 0), (-1, -1),
             0.8, colors.HexColor("#9ca3af")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ])
    )

    story.append(notice_table)

    # ========================================================
    # BUILD PDF
    # ========================================================

    doc.build(story)