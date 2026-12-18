from app.ai.consistency_engine import calculate_consistency


# ============================================================
# TEST 1 — VALID DOCUMENT
# ============================================================

valid_fields = {
    "name": "RAHUL SHARMA",
    "date_of_birth": "15/04/2002",
    "gender": "MALE",
    "id_number": "XXXX XXXX 1234",
    "address": "123 Sample Road, Pune, Maharashtra",
    "issue_date": "10/01/2025",
}


print("\n================ VALID DOCUMENT ================\n")

result = calculate_consistency(
    valid_fields
)

print("Score:", result["score"])
print("Level:", result["level"])
print(
    "Passed:",
    result["passed_checks"],
    "/",
    result["total_checks"]
)

print("\nChecks:")

for field, check in result["checks"].items():
    print(
        f"{field}: "
        f"present={check['present']}, "
        f"valid={check['valid']}"
    )

print("\nIssues:")

if result["issues"]:
    for issue in result["issues"]:
        print("-", issue)
else:
    print("No issues found.")


# ============================================================
# TEST 2 — INVALID DOCUMENT
# ============================================================

invalid_fields = {
    "name": None,
    "date_of_birth": "99/99/2025",
    "gender": "UNKNOWN",
    "id_number": None,
    "address": "A",
    "issue_date": "wrong",
}


print("\n\n================ INVALID DOCUMENT ================\n")

result = calculate_consistency(
    invalid_fields
)

print("Score:", result["score"])
print("Level:", result["level"])
print(
    "Passed:",
    result["passed_checks"],
    "/",
    result["total_checks"]
)

print("\nChecks:")

for field, check in result["checks"].items():
    print(
        f"{field}: "
        f"present={check['present']}, "
        f"valid={check['valid']}"
    )

print("\nIssues:")

if result["issues"]:
    for issue in result["issues"]:
        print("-", issue)
else:
    print("No issues found.")

print("\n===================================================\n")    