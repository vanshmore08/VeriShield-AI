import uuid
import enum

from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.database import Base


class DocumentStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    flagged = "flagged"
    approved = "approved"
    rejected = "rejected"
    needs_review = "needs_review"
    failed = "failed"


class Document(Base):
    __tablename__ = "documents"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    original_filename = Column(
        String,
        nullable=False
    )

    stored_filename = Column(
        String,
        nullable=False
    )

    content_type = Column(
        String,
        nullable=False
    )

    status = Column(
        Enum(DocumentStatus),
        nullable=False,
        default=DocumentStatus.pending
    )

    uploaded_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    reviewed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True
    )

    reviewed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    review_comment = Column(
        String,
        nullable=True
    )

    risk_score = Column(
        Integer,
        nullable=True
    )

    risk_level = Column(
        String,
        nullable=True
    )

    screening_reason = Column(
        String,
        nullable=True
    )

    screening_result = Column(
        JSON,
        nullable=True
    )

    face_verification_result = Column(
        JSON,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )