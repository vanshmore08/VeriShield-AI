import os

from app.database import SessionLocal
from app.models.user import User
from app.models.document import Document


# ============================================================
# DEMO FILES
# ============================================================

# Keep only the newest record for these files.
DEDUPLICATE_FILES = {
    "face_document_test.png",
    "06_two_page_test.pdf",
    "05_visual_test_base.png",
    "05_visual_test.png",
    "04_low_quality_source.png",
    "04_low_quality.png",
    "03_invalid_date.png",
    "02_missing_fields.png",
    "01_clean_document.png",
    "test.jpg",
    "test.pdf",
    "WhatsApp Image 2026-08-22 at 9.26.54 PM.jpeg",
    "WhatsApp Image 2026-08-22 at 9.26.53 PM (1).jpeg",
    "WhatsApp Image 2026-08-22 at 9.26.52 PM.jpeg",
}

# Reference photo should never appear in submitted documents.
DELETE_FILES = {
    "face_reference.jpg",
}


def delete_document_file(document):
    """
    Delete the physical uploaded document file.
    """

    upload_path = os.path.join(
        "uploads",
        document.stored_filename,
    )

    if os.path.exists(upload_path):
        try:
            os.remove(upload_path)

            print(
                f"Deleted file: {upload_path}"
            )

        except OSError as exc:
            print(
                f"Could not delete file "
                f"{upload_path}: {exc}"
            )


def main():

    db = SessionLocal()

    try:

        deleted_count = 0
        kept_count = 0

        # ====================================================
        # DELETE REFERENCE PHOTO RECORDS
        # ====================================================

        reference_documents = (
            db.query(Document)
            .filter(
                Document.original_filename.in_(
                    DELETE_FILES
                )
            )
            .all()
        )

        for document in reference_documents:

            print(
                f"Removing reference photo record: "
                f"{document.original_filename}"
            )

            # Remove physical file if it still exists.
            delete_document_file(
                document
            )

            db.delete(document)

            deleted_count += 1

        # Commit reference-photo deletion first.
        db.commit()

        # ====================================================
        # DEDUPLICATE DEMO FILES
        # ====================================================

        for filename in DEDUPLICATE_FILES:

            documents = (
                db.query(Document)
                .filter(
                    Document.original_filename
                    == filename
                )
                .order_by(
                    Document.created_at.desc()
                )
                .all()
            )

            if not documents:
                continue

            # Keep newest record.
            keep_document = documents[0]

            print(
                f"\nKEEP: "
                f"{filename} "
                f"(ID={keep_document.id})"
            )

            kept_count += 1

            # Delete older duplicate records.
            for duplicate in documents[1:]:

                print(
                    f"DELETE DUPLICATE: "
                    f"{duplicate.original_filename} "
                    f"(ID={duplicate.id})"
                )

                delete_document_file(
                    duplicate
                )

                db.delete(
                    duplicate
                )

                deleted_count += 1

            db.commit()

        # ====================================================
        # FINAL SUMMARY
        # ====================================================

        print("\n" + "=" * 60)
        print("DEMO DATA CLEANUP COMPLETE")
        print("=" * 60)

        print(
            f"Kept demo records   : {kept_count}"
        )

        print(
            f"Deleted records     : {deleted_count}"
        )

        print("=" * 60)

    except Exception as exc:

        db.rollback()

        print(
            "\nCleanup failed:"
        )

        print(exc)

    finally:

        db.close()


if __name__ == "__main__":
    main()