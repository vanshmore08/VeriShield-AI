from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, UserRole
from app.models.document import Document
from app.core.rbac import require_role
from app.core.security import hash_password


router = APIRouter(
    prefix="/api/admin",
    tags=["admin"],
)


# ============================================================
# CREATE OFFICER REQUEST / RESPONSE
# ============================================================

from pydantic import BaseModel, Field


class CreateOfficerRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class AdminUserOut(BaseModel):
    id: UUID
    username: str
    full_name: str
    role: str

    class Config:
        from_attributes = True


class UpdateUserRoleRequest(BaseModel):
    role: str


# ============================================================
# ADMIN ACCESS TEST
# ============================================================

@router.get("/test")
def admin_test(
    current_user: User = Depends(
        require_role(UserRole.admin)
    )
):
    return {
        "message": "Admin access granted",
        "username": current_user.username,
        "role": current_user.role.value,
    }


# ============================================================
# ALL DOCUMENTS FOR ADMIN
# ============================================================

@router.get("/documents")
def admin_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.admin)
    ),
):
    documents = (
        db.query(Document)
        .order_by(
            Document.created_at.desc()
        )
        .all()
    )

    result = []

    for document in documents:

        uploader = (
            db.query(User)
            .filter(
                User.id == document.uploaded_by
            )
            .first()
        )

        reviewer = None

        if document.reviewed_by:
            reviewer = (
                db.query(User)
                .filter(
                    User.id == document.reviewed_by
                )
                .first()
            )

        result.append(
            {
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
                    uploader.username
                    if uploader
                    else "Unknown"
                ),

                "uploaded_by_name": (
                    uploader.full_name
                    if uploader
                    else "Unknown"
                ),

                "reviewed_by": (
                    reviewer.username
                    if reviewer
                    else None
                ),

                "reviewed_by_name": (
                    reviewer.full_name
                    if reviewer
                    else None
                ),

                "review_comment": (
                    document.review_comment
                ),

                "reviewed_at": (
                    document.reviewed_at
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
        )

    return result


# ============================================================
# GET ALL USERS
# ============================================================

@router.get(
    "/users",
    response_model=list[AdminUserOut]
)
def admin_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.admin)
    ),
):
    users = (
        db.query(User)
        .order_by(
            User.created_at.desc()
        )
        .all()
    )

    return [
        AdminUserOut(
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            role=user.role.value,
        )
        for user in users
    ]


# ============================================================
# CREATE OFFICER ACCOUNT
# ============================================================

@router.post(
    "/users",
    response_model=AdminUserOut,
    status_code=status.HTTP_201_CREATED,
)
def create_officer(
    payload: CreateOfficerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.admin)
    ),
):
    username = payload.username.strip()

    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username cannot be empty.",
        )

    # Check duplicate username
    existing_user = (
        db.query(User)
        .filter(
            User.username == username
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists.",
        )

    # Hash officer password
    hashed_password = hash_password(
        payload.password
    )

    officer = User(
        username=username,
        full_name=payload.full_name.strip(),
        hashed_password=hashed_password,
        role=UserRole.officer,
    )

    db.add(officer)
    db.commit()
    db.refresh(officer)

    return AdminUserOut(
        id=officer.id,
        username=officer.username,
        full_name=officer.full_name,
        role=officer.role.value,
    )


# ============================================================
# CHANGE USER ROLE
# ============================================================

@router.patch(
    "/users/{user_id}/role",
    response_model=AdminUserOut,
)
def update_user_role(
    user_id: UUID,
    payload: UpdateUserRoleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.admin)
    ),
):
    user = (
        db.query(User)
        .filter(
            User.id == user_id
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    role_value = payload.role.strip().lower()

    if role_value not in {
        "officer",
        "admin",
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be either officer or admin.",
        )

    # Prevent admin from accidentally changing
    # their own account through this endpoint.
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot change your own role.",
        )

    user.role = UserRole(role_value)

    db.commit()
    db.refresh(user)

    return AdminUserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        role=user.role.value,
    )