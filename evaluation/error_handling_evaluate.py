
import requests
import time

API_URL = "http://127.0.0.1:8000/ask"

print("\n===================================")
print("      ERROR HANDLING EVALUATION")
print("===================================\n")


def run_test(name, question, expected_status=200):
    print(f"Test: {name}")
    print("-" * 50)

    try:
        response = requests.post(
            API_URL,
            json={"question": question},
            timeout=300
        )

        print(f"HTTP Status: {response.status_code}")

        if response.status_code == expected_status:
            print("Result: PASS")
            return True
        else:
            print("Result: FAIL")
            print(f"Response: {response.text[:500]}")
            return False

    except requests.exceptions.RequestException as error:
        print("Result: ERROR")
        print(error)
        return False

    finally:
        print()


results = []

# Test 1: Normal request
results.append(
    run_test(
        "Normal question",
        "What is Orange Valve Box?"
    )
)

# Test 2: Empty question
results.append(
    run_test(
        "Empty question validation",
        "",
        expected_status=422
    )
)

# Test 3: Whitespace-only question
results.append(
    run_test(
        "Whitespace-only question",
        "   "
    )
)

# Test 4: Unrelated document question
results.append(
    run_test(
        "Unrelated document question",
        "Explain the history of ancient Roman architecture."
    )
)

print("===================================")
print("       ERROR HANDLING REPORT")
print("===================================")

passed = sum(results)
total = len(results)

print(f"Tests passed: {passed}/{total}")
print(f"Tests failed: {total - passed}/{total}")

print("===================================\n")
