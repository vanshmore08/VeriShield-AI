from app.ai.pdf_processor import process_pdf


PDF_PATH = r"C:\Users\Vansh\Desktop\VeriShield AI\sample_documents\test.pdf"


print("\n================ PDF PROCESSING TEST ================\n")

result = process_pdf(PDF_PATH)

print("Success:", result["success"])
print("Pages:", result["page_count"])
print("Text Count:", result["text_count"])
print("OCR Confidence:", result["confidence"])
print("Image Quality:", result["image_quality"])
print("Forgery Score:", result["forgery_score"])

print("\nDetected Text:")

for text in result["text"]:
    print("-", text)

print("\nPage Results:")

for page in result["pages"]:
    print(page)

print("\nForgery Indicators:")

for indicator in result["forgery_indicators"]:
    print("-", indicator)

print("\nReason:")
print(result["reason"])