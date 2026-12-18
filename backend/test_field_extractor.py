from app.ai.ocr_engine import extract_text
from app.ai.field_extractor import extract_fields


image_path = "../sample_documents/test.jpg"

print("Running OCR...\n")

ocr_result = extract_text(image_path)

if not ocr_result["success"]:
    print("OCR failed:")
    print(ocr_result["reason"])
    raise SystemExit(1)

print("OCR successful.")
print("Confidence:", ocr_result["confidence"])

print("\n================ RAW OCR ================\n")

for text in ocr_result["text"]:
    print("-", text)


print("\n================ EXTRACTED FIELDS ================\n")

fields = extract_fields(
    ocr_result["text"]
)

for key, value in fields.items():
    print(f"{key}: {value}")

print("\n===================================================\n")