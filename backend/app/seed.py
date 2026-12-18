import os
from app.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import hash_password


def seed():
    officer_password = os.getenv("SEED_OFFICER_PASSWORD")
    admin_password = os.getenv("SEED_ADMIN_PASSWORD")

    if not officer_password or not admin_password:
        raise RuntimeError(
            "Set SEED_OFFICER_PASSWORD and SEED_ADMIN_PASSWORD "
            "environment variables before running seed."
        )

    db = SessionLocal()

    try:
        if db.query(User).filter(User.username == "officer1").first():
            print("Seed users already exist. Skipping.")
            return

        officer = User(
            username="officer1",
            full_name="Test Officer",
            hashed_password=hash_password(officer_password),
            role=UserRole.officer,
        )

        admin = User(
            username="admin1",
            full_name="Test Admin",
            hashed_password=hash_password(admin_password),
            role=UserRole.admin,
        )

        db.add_all([officer, admin])
        db.commit()

        print("Demo users created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()