import os
import uuid
import shutil
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
    status,
    Body,
)

from fastapi.responses import FileResponse
from fastapi.encoders import jsonable_encoder

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.core.rbac import get_current_user

from app.ai.risk_engine import calculate_risk_score
from app.ai.image_quality import analyze_image_quality
from app.ai.ocr_engine import extract_text
from app.ai.field_extractor import extract_fields
from app.ai.consistency_engine import calculate_consistency
from app.ai.forgery_detector import detect_forgery
from app.ai.pdf_processor import process_pdf
from app.ai.face_verification import compare_faces
from app.ai.report_generator import generate_screening_report


# ============================================================
# ROUTER CONFIGURATION
# ============================================================

router = APIRouter(
    prefix="/api/documents",
    tags=["documents"],
)

UPLOAD_DIR = "uploads"

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "application/pdf",
}


# ============================================================
# UPLOAD DOCUMENT
# ============================================================

@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPG, PNG and PDF files are allowed.",
        )

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True,
    )

    extension = os.path.splitext(
        file.filename or ""
    )[1].lower()

    stored_filename = (
        f"{uuid.uuid4()}{extension}"
    )

    file_path = os.path.join(
        UPLOAD_DIR,
        stored_filename,
    )

    try:
        with open(
            file_path,
            "wb",
        ) as buffer:
            shutil.copyfileobj(
                file.file,
                buffer,
            )

        document = Document(
            original_filename=(
                file.filename or "unknown"
            ),
            stored_filename=stored_filename,
            content_type=file.content_type,
            status=DocumentStatus.pending,
            uploaded_by=current_user.id,
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return {
            "message": (
                "Document uploaded successfully"
            ),
            "document_id": str(
                document.id
            ),
            "original_filename": (
                document.original_filename
            ),
            "status": (
                document.status.value
            ),
            "uploaded_by": (
                current_user.username
            ),
        }

    except Exception as exc:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except OSError:
            pass

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                f"Document upload failed: {str(exc)}"
            ),
        )


# ============================================================
# LIST DOCUMENTS
# ============================================================

@router.get("/")
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    documents = (
        db.query(Document)
        .filter(
            Document.uploaded_by
            == current_user.id
        )
        .order_by(
            Document.created_at.desc()
        )
        .all()
    )

    return [
        {
            "document_id": str(
                document.id
            ),
            "original_filename": (
                document.original_filename
            ),
            "content_type": (
                document.content_type
            ),
            "status": (
                document.status.value
            ),
            "uploaded_by": (
                current_user.username
            ),
            "created_at": (
                document.created_at
            ),
            "risk_score": (
                document.risk_score
            ),
            "risk_level": (
                document.risk_level
            ),
            "screening_reason": (
                document.screening_reason
            ),
        }
        for document in documents
    ]


# ============================================================
# GET SINGLE DOCUMENT
# ============================================================

@router.get("/{document_id}")
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.uploaded_by
            == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return {
        "document_id": str(
            document.id
        ),
        "original_filename": (
            document.original_filename
        ),
        "stored_filename": (
            document.stored_filename
        ),
        "content_type": (
            document.content_type
        ),
        "status": (
            document.status.value
        ),
        "uploaded_by": (
            current_user.username
        ),
        "created_at": (
            document.created_at
        ),
        "risk_score": (
            document.risk_score
        ),
        "risk_level": (
            document.risk_level
        ),
        "screening_reason": (
            document.screening_reason
        ),

        # SAVED AI RESULTS
        "screening_result": (
            document.screening_result
        ),

        "face_verification_result": (
            document.face_verification_result
        ),
    }

# ============================================================
# OFFICER REVIEW
# ============================================================

@router.patch("/{document_id}/review")
def review_document(
    document_id: str,
    decision: str,
    comment: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    allowed_decisions = {
        "approved",
        "rejected",
        "needs_review",
    }

    if decision not in allowed_decisions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Invalid decision. Use approved, "
                "rejected, or needs_review."
            ),
        )

    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.uploaded_by
            == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    document.status = (
        DocumentStatus(decision)
    )

    document.reviewed_by = (
        current_user.id
    )

    document.reviewed_at = (
        datetime.now(timezone.utc)
    )

    document.review_comment = comment

    db.commit()
    db.refresh(document)

    return {
        "message": (
            "Document review updated successfully"
        ),
        "document_id": str(
            document.id
        ),
        "status": (
            document.status.value
        ),
        "reviewed_by": (
            current_user.username
        ),
        "review_comment": (
            document.review_comment
        ),
        "reviewed_at": (
            document.reviewed_at
        ),
    }


# ============================================================
# AI SCREENING
# ============================================================

@router.post("/{document_id}/screen")
def screen_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.uploaded_by
            == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # ========================================================
    # START PROCESSING
    # ========================================================

    document.status = (
        DocumentStatus.processing
    )

    db.commit()

    # ========================================================
    # FILE PATH
    # ========================================================

    file_path = os.path.join(
        UPLOAD_DIR,
        document.stored_filename,
    )

    if not os.path.exists(
        file_path
    ):
        document.status = (
            DocumentStatus.failed
        )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored document file not found.",
        )

    # ========================================================
    # DEFAULT RESULTS
    # ========================================================

    ocr_result = {
        "success": False,
        "text": [],
        "text_count": 0,
        "confidence": 0.0,
        "reason": "OCR not executed.",
        "pages": [],
    }

    image_quality = 0.0

    forgery_score = 0.0

    forgery_result = {
        "success": False,
        "forgery_score": 0.0,
        "risk_level": "unknown",
        "indicators": [],
        "suspicious_regions": [],
        "pages": [],
        "reason": (
            "Forgery analysis not executed."
        ),
    }

    processing_type = "unknown"

    pdf_page_fields = []

    # ========================================================
    # IMAGE PROCESSING
    # ========================================================

    if document.content_type in {
        "image/jpeg",
        "image/png",
    }:

        processing_type = "image"

        # ----------------------------------------------------
        # OCR
        # ----------------------------------------------------

        ocr_result = extract_text(
            file_path
        )

        if ocr_result["success"]:
            ocr_confidence = float(
                ocr_result["confidence"]
            )
        else:
            ocr_confidence = 0.0

        # ----------------------------------------------------
        # IMAGE QUALITY
        # ----------------------------------------------------

        image_quality_result = (
            analyze_image_quality(
                file_path
            )
        )

        if image_quality_result["success"]:
            image_quality = float(
                image_quality_result[
                    "quality_score"
                ]
            )
        else:
            image_quality = 0.0

        # ----------------------------------------------------
        # FORGERY
        # ----------------------------------------------------

        forgery_result = detect_forgery(
            file_path
        )

        if forgery_result["success"]:
            forgery_score = float(
                forgery_result[
                    "forgery_score"
                ]
            )
        else:
            forgery_score = 0.0

    # ========================================================
    # PDF PROCESSING
    # ========================================================

    elif document.content_type == (
        "application/pdf"
    ):

        processing_type = "pdf"

        pdf_result = process_pdf(
            file_path
        )

        if not pdf_result["success"]:

            document.status = (
                DocumentStatus.failed
            )

            db.commit()

            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail=pdf_result["reason"],
            )

        # ----------------------------------------------------
        # PDF OCR RESULT
        # ----------------------------------------------------

        ocr_result = {
            "success": True,
            "text": (
                pdf_result["text"]
            ),
            "text_count": (
                pdf_result["text_count"]
            ),
            "confidence": (
                pdf_result["confidence"]
            ),
            "reason": (
                pdf_result["reason"]
            ),
            "pages": (
                pdf_result["pages"]
            ),
        }

        ocr_confidence = float(
            pdf_result["confidence"]
        )

        # ----------------------------------------------------
        # PAGE-BY-PAGE FIELD EXTRACTION
        # ----------------------------------------------------

        for page in pdf_result.get(
            "pages",
            [],
        ):

            page_fields = (
                extract_fields(
                    page.get(
                        "text",
                        [],
                    )
                )
            )

            pdf_page_fields.append(
                {
                    "page": page.get(
                        "page"
                    ),
                    "fields": page_fields,
                }
            )

        # ----------------------------------------------------
        # PDF IMAGE QUALITY
        # ----------------------------------------------------

        image_quality = float(
            pdf_result["image_quality"]
        )

        # ----------------------------------------------------
        # PDF FORGERY
        # ----------------------------------------------------

        forgery_score = float(
            pdf_result["forgery_score"]
        )

        calculated_forgery_risk = (
            "high"
            if forgery_score >= 0.70
            else "medium"
            if forgery_score >= 0.40
            else "low"
        )

        # ----------------------------------------------------
        # COLLECT PAGE SUSPICIOUS REGIONS
        # ----------------------------------------------------

        pdf_suspicious_regions = []

        for page in pdf_result.get(
            "pages",
            [],
        ):

            page_number = page.get(
                "page"
            )

            page_regions = page.get(
                "suspicious_regions",
                [],
            )

            for region in page_regions:

                region_with_page = {
                    **region,
                    "page": page_number,
                }

                pdf_suspicious_regions.append(
                    region_with_page
                )

        forgery_result = {
            "success": True,
            "forgery_score": (
                forgery_score
            ),
            "risk_level": (
                calculated_forgery_risk
            ),
            "indicators": (
                pdf_result[
                    "forgery_indicators"
                ]
            ),
            "suspicious_regions": (
                pdf_suspicious_regions
            ),
            "pages": (
                pdf_result["pages"]
            ),
            "reason": (
                pdf_result["reason"]
            ),
        }

    # ========================================================
    # UNSUPPORTED TYPE
    # ========================================================

    else:

        document.status = (
            DocumentStatus.failed
        )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported document type.",
        )

    # ========================================================
    # STRUCTURED FIELD EXTRACTION
    # ========================================================

    extracted_fields = extract_fields(
        ocr_result.get(
            "text",
            [],
        )
    )

    # ========================================================
    # CONSISTENCY ANALYSIS
    # ========================================================

    consistency_result = (
        calculate_consistency(
            extracted_fields
        )
    )

    consistency_score = float(
        consistency_result["score"]
    )

    # ========================================================
    # WEIGHTED RISK ENGINE
    #
    # Face is intentionally unavailable during /screen.
    # Face verification runs separately.
    # ========================================================

    risk_result = calculate_risk_score(
        ocr_confidence=ocr_confidence,
        image_quality=image_quality,
        consistency_score=(
            consistency_score
        ),
        forgery_score=forgery_score,
        face_similarity=None,
        face_signal="unavailable",
    )

    risk_score = risk_result[
        "risk_score"
    ]

    risk_level = risk_result[
        "risk_level"
    ]

    # ========================================================
    # CONSISTENCY EXPLANATION
    # ========================================================

    if consistency_result["issues"]:

        consistency_reason = " ".join(
            consistency_result[
                "issues"
            ]
        )

    else:

        consistency_reason = (
            "No consistency issues detected."
        )

    # ========================================================
    # FORGERY EXPLANATION
    # ========================================================

    forgery_indicators = (
        forgery_result.get(
            "indicators",
            [],
        )
    )

    if forgery_indicators:

        forgery_reason = " ".join(
            forgery_indicators
        )

    else:

        forgery_reason = (
            "No strong visual tampering "
            "indicators detected."
        )

    # ========================================================
    # SCREENING EXPLANATION
    # ========================================================

    screening_reason = (
        f"Processing type: {processing_type}. "
        f"OCR confidence: "
        f"{ocr_confidence:.2f}. "
        f"Image quality: "
        f"{image_quality:.2f}. "
        f"Consistency score: "
        f"{consistency_score:.2f}. "
        f"Detected "
        f"{ocr_result['text_count']} "
        f"text elements. "
        f"{consistency_reason} "
        f"Forgery score: "
        f"{forgery_score:.2f}. "
        f"{forgery_reason} "
        f"Overall risk score: "
        f"{risk_score}/100. "
        f"Risk level: "
        f"{risk_level}."
    )

    # ========================================================
    # SAVE SCREENING RESULT
    # ========================================================

    document.risk_score = risk_score
    document.risk_level = risk_level
    document.screening_reason = (
        screening_reason
    )
    document.status = (
        DocumentStatus.completed
    )

    # ========================================================
    # BUILD AND PERSIST COMPLETE SCREENING RESULT
    # ========================================================

    # ========================================================
    # RETURN COMPLETE SCREENING RESULT
    # ========================================================

    screening_result = {
        "message": (
            "Document screening completed"
        ),
        "document_id": str(
            document.id
        ),
        "status": (
            document.status.value
        ),
        "risk_score": (
            document.risk_score
        ),
        "risk_level": (
            document.risk_level
        ),
        "screening_reason": (
            document.screening_reason
        ),
        "processing_type": (
            processing_type
        ),

        # ----------------------------------------------------
        # RISK ANALYSIS
        # ----------------------------------------------------

        "risk_analysis": {
            "components": (
                risk_result[
                    "components"
                ]
            ),
            "reasons": (
                risk_result[
                    "reasons"
                ]
            ),
            "summary": (
                risk_result[
                    "summary"
                ]
            ),
        },

        # ----------------------------------------------------
        # OCR
        # ----------------------------------------------------

        "ocr": {
            "success": (
                ocr_result[
                    "success"
                ]
            ),
            "text_count": (
                ocr_result[
                    "text_count"
                ]
            ),
            "confidence": (
                ocr_result[
                    "confidence"
                ]
            ),
            "text": (
                ocr_result[
                    "text"
                ]
            ),
            "reason": (
                ocr_result[
                    "reason"
                ]
            ),
            "pages": (
                ocr_result.get(
                    "pages",
                    [],
                )
            ),
        },

        # ----------------------------------------------------
        # EXTRACTED FIELDS
        # ----------------------------------------------------

        "extracted_fields": (
            extracted_fields
        ),

        "page_extracted_fields": (
            pdf_page_fields
            if processing_type == "pdf"
            else []
        ),

        # ----------------------------------------------------
        # IMAGE QUALITY
        # ----------------------------------------------------

        "image_quality": (
            image_quality
        ),

        # ----------------------------------------------------
        # CONSISTENCY
        # ----------------------------------------------------

        "consistency_score": (
            consistency_score
        ),

        "consistency": {
            "score": (
                consistency_result[
                    "score"
                ]
            ),
            "level": (
                consistency_result[
                    "level"
                ]
            ),
            "passed_checks": (
                consistency_result[
                    "passed_checks"
                ]
            ),
            "total_checks": (
                consistency_result[
                    "total_checks"
                ]
            ),
            "checks": (
                consistency_result[
                    "checks"
                ]
            ),
            "issues": (
                consistency_result[
                    "issues"
                ]
            ),
        },

        # ----------------------------------------------------
        # FORGERY
        # ----------------------------------------------------

        "forgery_score": (
            forgery_score
        ),

        "forgery": {
            "success": (
                forgery_result[
                    "success"
                ]
            ),
            "score": (
                forgery_result[
                    "forgery_score"
                ]
            ),
            "risk_level": (
                forgery_result[
                    "risk_level"
                ]
            ),
            "indicators": (
                forgery_result[
                    "indicators"
                ]
            ),
            "edge_ratio": (
                forgery_result.get(
                    "edge_ratio"
                )
            ),
            "noise_score": (
                forgery_result.get(
                    "noise_score"
                )
            ),
            "ela_score": (
                forgery_result.get(
                    "ela_score"
                )
            ),
            "resolution": (
                forgery_result.get(
                    "resolution"
                )
            ),
            "pages": (
                forgery_result.get(
                    "pages",
                    [],
                )
            ),
            "suspicious_regions": (
                forgery_result.get(
                    "suspicious_regions",
                    [],
                )
            ),
            "reason": (
                forgery_result[
                    "reason"
                ]
            ),
        },
    }

    document.screening_result = jsonable_encoder(
        screening_result
    )

    db.commit()
    db.refresh(document)

    return screening_result


# ============================================================
# FACE VERIFICATION + FUSED RISK
# ============================================================

@router.post("/{document_id}/face-verify")
def face_verify_document(
    document_id: str,
    reference_file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Compare a reference face against the selected image document
    and calculate fused screening risk.

    Face verification is an officer-assistance signal only.
    It does not establish identity or document authenticity.
    """

    # ========================================================
    # FIND DOCUMENT
    # ========================================================

    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.uploaded_by
            == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # ========================================================
    # REFERENCE FILE VALIDATION
    # ========================================================

    allowed_reference_types = {
        "image/jpeg",
        "image/png",
    }

    if reference_file.content_type not in allowed_reference_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Reference face image must be JPG or PNG."
            ),
        )

    # ========================================================
    # DOCUMENT TYPE VALIDATION
    # ========================================================

    if document.content_type not in {
        "image/jpeg",
        "image/png",
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Face verification currently supports "
                "JPG and PNG documents only."
            ),
        )

    # ========================================================
    # DOCUMENT PATH
    # ========================================================

    document_path = os.path.join(
        UPLOAD_DIR,
        document.stored_filename,
    )

    if not os.path.exists(
        document_path
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored document file not found.",
        )

    # ========================================================
    # TEMPORARY REFERENCE IMAGE
    # ========================================================

    reference_directory = os.path.join(
        UPLOAD_DIR,
        "face_references",
    )

    os.makedirs(
        reference_directory,
        exist_ok=True,
    )

    reference_extension = (
        ".png"
        if reference_file.content_type == "image/png"
        else ".jpg"
    )

    reference_filename = (
        f"reference_{uuid.uuid4()}"
        f"{reference_extension}"
    )

    reference_path = os.path.join(
        reference_directory,
        reference_filename,
    )

    try:

        with open(
            reference_path,
            "wb",
        ) as buffer:
            shutil.copyfileobj(
                reference_file.file,
                buffer,
            )

        # ====================================================
        # FACE VERIFICATION
        # ====================================================

        face_result = compare_faces(
            reference_image_path=reference_path,
            document_image_path=document_path,
        )

        if not face_result.get(
            "success"
        ):
            raise HTTPException(
                status_code=(
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                ),
                detail=face_result.get(
                    "reason",
                    "Face verification failed.",
                ),
            )

        # ====================================================
        # OCR
        # ====================================================

        ocr_result = extract_text(
            document_path
        )

        if ocr_result.get(
            "success"
        ):
            ocr_confidence = float(
                ocr_result.get(
                    "confidence",
                    0.0,
                )
            )

            ocr_text = ocr_result.get(
                "text",
                [],
            )

            ocr_text_count = ocr_result.get(
                "text_count",
                0,
            )

        else:
            ocr_confidence = 0.0
            ocr_text = []
            ocr_text_count = 0

        # ====================================================
        # FIELD EXTRACTION
        # ====================================================

        extracted_fields = extract_fields(
            ocr_text
        )

        # ====================================================
        # CONSISTENCY
        # ====================================================

        consistency_result = (
            calculate_consistency(
                extracted_fields
            )
        )

        consistency_score = float(
            consistency_result.get(
                "score",
                0.0,
            )
        )

        # ====================================================
        # IMAGE QUALITY
        # ====================================================

        quality_result = (
            analyze_image_quality(
                document_path
            )
        )

        if quality_result.get(
            "success"
        ):
            image_quality = float(
                quality_result.get(
                    "quality_score",
                    0.0,
                )
            )
        else:
            image_quality = 0.0

        # ====================================================
        # FORGERY
        # ====================================================

        forgery_result = detect_forgery(
            document_path
        )

        if forgery_result.get(
            "success"
        ):
            forgery_score = float(
                forgery_result.get(
                    "forgery_score",
                    0.0,
                )
            )
        else:
            forgery_score = 0.0

        # ====================================================
        # FACE SIGNAL
        # ========================================================

        face_similarity = (
            face_result.get(
                "similarity_score"
            )
        )

        face_signal = (
            face_result.get(
                "verification_signal",
                "unavailable",
            )
        )

        # ====================================================
        # FUSED RISK
        # ========================================================

        risk_result = calculate_risk_score(
            ocr_confidence=ocr_confidence,
            image_quality=image_quality,
            consistency_score=(
                consistency_score
            ),
            forgery_score=forgery_score,
            face_similarity=face_similarity,
            face_signal=face_signal,
        )

        risk_score = risk_result[
            "risk_score"
        ]

        risk_level = risk_result[
            "risk_level"
        ]

        # ====================================================
        # FACE REASON
        # ========================================================

        if face_signal == "supportive":

            face_reason = (
                "Face similarity produced a "
                "supportive screening signal."
            )

        elif face_signal == "inconclusive":

            face_reason = (
                "Face similarity was inconclusive "
                "and requires additional verification."
            )

        elif face_signal == "not_supportive":

            face_reason = (
                "Face similarity was not supportive "
                "and requires officer verification."
            )

        else:

            face_reason = (
                "Face verification was unavailable."
            )

        # ====================================================
        # FUSED SCREENING REASON
        # ========================================================

        face_similarity_text = (
            f"{face_similarity:.4f}"
            if face_similarity is not None
            else "N/A"
        )

        fused_screening_reason = (
            f"Fused screening update. "
            f"OCR confidence: "
            f"{ocr_confidence:.2f}. "
            f"Image quality: "
            f"{image_quality:.2f}. "
            f"Consistency score: "
            f"{consistency_score:.2f}. "
            f"Forgery score: "
            f"{forgery_score:.2f}. "
            f"Face similarity: "
            f"{face_similarity_text}. "
            f"Face signal: "
            f"{face_signal}. "
            f"{face_reason} "
            f"Overall risk score: "
            f"{risk_score}/100. "
            f"Risk level: "
            f"{risk_level}."
        )

        # ====================================================
        # SAVE FUSED RESULT
        # ========================================================

        document.risk_score = (
            risk_score
        )

        document.risk_level = (
            risk_level
        )

        document.screening_reason = (
            fused_screening_reason
        )

        # Keep final human decision separate.
        document.status = (
            DocumentStatus.completed
        )

        # ====================================================
        # BUILD COMPLETE FACE-VERIFICATION RESULT
        # ========================================================

        # ====================================================
        # RETURN RESULT
        # ========================================================

        face_verification_result = {
            "message": (
                "Face verification and fused "
                "risk analysis completed"
            ),

            "document_id": str(
                document.id
            ),

            "document_filename": (
                document.original_filename
            ),

            # ------------------------------------------------
            # FACE RESULT
            # ------------------------------------------------

            "reference_face_detected": (
                face_result.get(
                    "reference_face_detected",
                    False,
                )
            ),

            "document_face_detected": (
                face_result.get(
                    "document_face_detected",
                    False,
                )
            ),

            "reference_face_count": (
                face_result.get(
                    "reference_face_count",
                    0,
                )
            ),

            "document_face_count": (
                face_result.get(
                    "document_face_count",
                    0,
                )
            ),

            "similarity_score": (
                face_similarity
            ),

            "verification_signal": (
                face_signal
            ),

            "reference_face": (
                face_result.get(
                    "reference_face"
                )
            ),

            "document_face": (
                face_result.get(
                    "document_face"
                )
            ),

            # ------------------------------------------------
            # FUSED RISK
            # ------------------------------------------------

            "fused_risk": {
                "risk_score": (
                    risk_score
                ),

                "risk_level": (
                    risk_level
                ),

                "components": (
                    risk_result[
                        "components"
                    ]
                ),

                "reasons": (
                    risk_result[
                        "reasons"
                    ]
                ),

                "summary": (
                    risk_result[
                        "summary"
                    ]
                ),

                "face_risk_contribution": (
                    risk_result[
                        "face"
                    ][
                        "risk_contribution"
                    ]
                ),
            },

            # ------------------------------------------------
            # DOCUMENT SIGNALS
            # ------------------------------------------------

            "document_signals": {
                "ocr_confidence": (
                    ocr_confidence
                ),

                "text_count": (
                    ocr_text_count
                ),

                "image_quality": (
                    image_quality
                ),

                "consistency_score": (
                    consistency_score
                ),

                "forgery_score": (
                    forgery_score
                ),
            },

            # ------------------------------------------------
            # EXTRACTED FIELDS
            # ------------------------------------------------

            "extracted_fields": (
                extracted_fields
            ),

            # ------------------------------------------------
            # CONSISTENCY
            # ------------------------------------------------

            "consistency": {
                "score": (
                    consistency_result[
                        "score"
                    ]
                ),

                "level": (
                    consistency_result[
                        "level"
                    ]
                ),

                "passed_checks": (
                    consistency_result[
                        "passed_checks"
                    ]
                ),

                "total_checks": (
                    consistency_result[
                        "total_checks"
                    ]
                ),

                "checks": (
                    consistency_result[
                        "checks"
                    ]
                ),

                "issues": (
                    consistency_result[
                        "issues"
                    ]
                ),
            },

            "face_reason": (
                face_reason
            ),

            "ai_notice": (
                "Face similarity and automated risk "
                "analysis are screening assistance signals. "
                "They do not establish identity or "
                "document authenticity by themselves. "
                "The final decision must be made by "
                "the authorized officer."
            ),
        }

        document.face_verification_result = jsonable_encoder(
            face_verification_result
        )

        db.commit()
        db.refresh(document)

        return face_verification_result

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=(
                "Face verification and risk fusion "
                f"failed: {str(exc)}"
            ),
        )

    finally:
        # Always remove temporary reference image.
        try:
            if os.path.exists(
                reference_path
            ):
                os.remove(
                    reference_path
                )
        except OSError:
            pass


# ============================================================
# SCREENING REPORT GENERATION
# ============================================================

@router.post("/{document_id}/report")
def generate_document_report(
    document_id: str,
    payload: dict = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate a PDF screening report from the current
    screening result and optional face-verification result.

    The report is an informational screening record.
    It does not establish identity or document authenticity.
    """

    # ========================================================
    # FIND DOCUMENT
    # ========================================================

    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.uploaded_by
            == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    # ========================================================
    # GET SCREENING RESULT
    # ========================================================

    screening = (
        payload.get("screening")
        or document.screening_result
    )

    if not screening:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Screening result is required.",
        )

    # ========================================================
    # OPTIONAL FACE RESULT
    # ========================================================

    face_result = (
        payload.get("face_result")
        or document.face_verification_result
    )

    # ========================================================
    # OFFICER DECISION
    # ========================================================

    officer_decision = payload.get(
        "officer_decision"
    )

    if not officer_decision:
        if document.status in {
            DocumentStatus.approved,
            DocumentStatus.rejected,
            DocumentStatus.needs_review,
        }:
            officer_decision = document.status.value
        else:
            officer_decision = "Pending officer decision"

    # ========================================================
    # REVIEWER
    # ========================================================

    reviewer = current_user.username

    if document.reviewed_by:

        reviewer_user = (
            db.query(User)
            .filter(
                User.id
                == document.reviewed_by
            )
            .first()
        )

        if reviewer_user:
            reviewer = (
                reviewer_user.username
            )

    # ========================================================
    # REPORT DIRECTORY
    # ========================================================

    report_directory = os.path.join(
        "reports"
    )

    os.makedirs(
        report_directory,
        exist_ok=True,
    )

    # ========================================================
    # REPORT FILE NAME
    # ========================================================

    report_filename = (
        f"verishield_report_"
        f"{document.id}.pdf"
    )

    report_path = os.path.join(
        report_directory,
        report_filename,
    )

    # ========================================================
    # DOCUMENT DATA
    # ========================================================

    document_data = {
        "document_id": str(
            document.id
        ),

        "original_filename": (
            document.original_filename
        ),
    }

    # ========================================================
    # GENERATE REPORT
    # ========================================================

    try:

        generate_screening_report(
            output_path=report_path,
            document=document_data,
            screening=screening,
            face_result=face_result,
            officer_decision=(
                officer_decision
            ),
            reviewer=reviewer,
        )

    except Exception as exc:

        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=(
                "Unable to generate screening report: "
                f"{str(exc)}"
            ),
        )

    # ========================================================
    # VERIFY REPORT FILE
    # ========================================================

    if not os.path.exists(
        report_path
    ):
        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail="Report file was not created.",
        )

    # ========================================================
    # RETURN PDF
    # ========================================================

    return FileResponse(
        path=report_path,
        media_type="application/pdf",
        filename=report_filename,
    )