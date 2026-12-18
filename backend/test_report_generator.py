from app.ai.report_generator import generate_screening_report


OUTPUT_PATH = (
    r"C:\Users\Vansh\Desktop\VeriShield AI"
    r"\sample_documents\demo_tests"
    r"\verishield_test_report.pdf"
)


DOCUMENT = {
    "document_id": "DEMO-001",
    "original_filename": "face_document_test.png",
}


SCREENING = {
    "processing_type": "image",

    "risk_score": 9,

    "risk_level": "low",

    "screening_reason": (
        "Processing type: image. "
        "OCR confidence: 0.99. "
        "Image quality: 0.64. "
        "Consistency score: 1.00. "
        "Detected 10 text elements. "
        "No consistency issues detected. "
        "Forgery score: 0.10. "
        "Overall risk score: 9/100. "
        "Risk level: low."
    ),

    "risk_analysis": {
        "components": {
            "ocr": {
                "risk_contribution": 0.2,
                "weight": 20,
            },
            "image_quality": {
                "risk_contribution": 5.4,
                "weight": 15,
            },
            "consistency": {
                "risk_contribution": 0,
                "weight": 25,
            },
            "forgery": {
                "risk_contribution": 3,
                "weight": 30,
            },
            "face": {
                "risk_contribution": 0,
                "weight": 10,
            },
        }
    },

    "ocr": {
        "confidence": 0.99,
        "text_count": 10,
        "text": [
            "IDENTITY DOCUMENT",
            "Name : RAHUL SHARMA",
            "Date of Birth: 15/04/2002",
            "Gender : MALE",
            "ID Number : XXXX XXXX 1234",
            "Address : 123 Sample Road",
            "Pune, Maharashtra",
            "Issue Date : 10/01/2025",
        ],
    },

    "extracted_fields": {
        "name": "RAHUL SHARMA",
        "date_of_birth": "15/04/2002",
        "gender": "MALE",
        "id_number": "XXXX XXXX 1234",
        "address": "123 Sample Road, Pune, Maharashtra",
        "issue_date": "10/01/2025",
    },

    "consistency": {
        "score": 1.0,
        "passed_checks": 6,
        "total_checks": 6,
        "issues": [],
    },

    "forgery": {
        "score": 0.10,
        "risk_level": "low",
        "indicators": [
            "Image resolution is relatively low.",
            "5 visually unusual region(s) identified for officer review.",
        ],
        "suspicious_regions": [
            {
                "x": 42,
                "y": 360,
                "width": 208,
                "height": 5,
                "score": 0.86,
            }
        ],
    },

    "image_quality": 0.64,
}


FACE_RESULT = {
    "reference_face_detected": True,
    "document_face_detected": True,
    "reference_face_count": 1,
    "document_face_count": 1,
    "similarity_score": 0.9299,
    "verification_signal": "supportive",
}


def main():
    generate_screening_report(
        output_path=OUTPUT_PATH,
        document=DOCUMENT,
        screening=SCREENING,
        face_result=FACE_RESULT,
        officer_decision="approved",
        reviewer="officer1",
    )

    print(
        f"\nReport created successfully:\n{OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()  