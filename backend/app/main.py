from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.api import auth
from app.api import admin
from app.api import documents


app = FastAPI(
    title="VeriShield AI",
    description=(
        "AI-assisted first-level identity document screening "
        "(decision-support tool). AI ASSISTS. OFFICER DECIDES."
    ),
    version="0.1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Authentication routes
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(documents.router)


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):

    db_status = "unknown"

    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"

    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "ok",
        "service": "VeriShield AI Backend",
        "environment": settings.app_env,
        "database": db_status,
    }