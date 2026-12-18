from app.ai.forgery_detector import detect_forgery


image_path = "../sample_documents/test.jpg"

print("Running forgery detection...\n")

result = detect_forgery(image_path)

print("================ FORGERY ANALYSIS ================\n")

print("Success:", result["success"])
print("Forgery Score:", result["forgery_score"])
print("Risk Level:", result["risk_level"])

print("\nIndicators:")

for indicator in result["indicators"]:
    print("-", indicator)

print("\nEdge Ratio:", result.get("edge_ratio"))
print("Noise Score:", result.get("noise_score"))
print("Resolution:", result.get("resolution"))

print("\nReason:")
print(result["reason"])

print("\n===================================================")