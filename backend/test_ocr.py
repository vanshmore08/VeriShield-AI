import os

from app.ai.ocr_engine import extract_text


# Get project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

# Test image path
image_path = os.path.join(
    BASE_DIR,
    "sample_documents",
    "test.jpg"
)


print("Testing image:")
print(image_path)


result = extract_text(image_path)


print("\n================ OCR RESULT ================\n")

print("Success:", result["success"])
print("Text Count:", result["text_count"])
print("Confidence:", result["confidence"])

print("\nDetected Text:")

for text in result["text"]:
    print("-", text)

print("\nReason:", result["reason"])

print("\n============================================\n")