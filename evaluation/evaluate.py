
import json
import time
import requests
from pathlib import Path

# -----------------------------
# CONFIGURATION
# -----------------------------

API_URL = "http://127.0.0.1:8000/ask"

BASE_DIR = Path(__file__).resolve().parent

TEST_FILE = BASE_DIR / "test_questions.json"

# -----------------------------
# LOAD TEST DATA
# -----------------------------

with open(TEST_FILE, "r", encoding="utf-8") as file:
    test_cases = json.load(file)

# -----------------------------
# EVALUATION
# -----------------------------

results = []

routing_passed = 0
keyword_passed = 0
api_success = 0

total_time = 0

print("\n===================================")
print("   AGENTIC RAG EVALUATION")
print("===================================\n")

for index, test in enumerate(test_cases, start=1):

    question = test["question"]
    expected_agent = test["expected_agent"].lower()
    expected_keywords = test.get("expected_keywords", [])

    print(f"\nTEST {index}: {question}")
    print("-" * 50)

    start_time = time.perf_counter()

    try:
        response = requests.post(
            API_URL,
            json={"question": question},
            timeout=300
        )

        elapsed = time.perf_counter() - start_time
        total_time += elapsed

        response.raise_for_status()

        data = response.json()

        api_success += 1

        actual_agent = data.get("agent", "").lower()
        answer = data.get("answer", "")

        # Check routing
        route_ok = actual_agent == expected_agent

        if route_ok:
            routing_passed += 1

        # Check expected keywords
        missing_keywords = [
            keyword
            for keyword in expected_keywords
            if keyword.lower() not in answer.lower()
        ]

        keyword_ok = len(missing_keywords) == 0

        if keyword_ok:
            keyword_passed += 1

        # Display results
        print(f"Expected Agent : {expected_agent}")
        print(f"Actual Agent   : {actual_agent}")
        print(f"Routing        : {'PASS' if route_ok else 'FAIL'}")

        if expected_keywords:
            print(f"Keywords       : {'PASS' if keyword_ok else 'FAIL'}")
            print(f"Missing        : {missing_keywords}")
        else:
            print("Keywords       : N/A (no keywords configured)")

        print(f"Response Time  : {elapsed:.2f} seconds")
        print(f"API Status     : SUCCESS")

        results.append({
            "question": question,
            "expected_agent": expected_agent,
            "actual_agent": actual_agent,
            "routing_pass": route_ok,
            "keyword_pass": keyword_ok,
            "missing_keywords": missing_keywords,
            "response_time": round(elapsed, 2),
            "api_success": True
        })

    except Exception as error:

        elapsed = time.perf_counter() - start_time
        total_time += elapsed

        print(f"API Status     : FAILED")
        print(f"Error          : {error}")

        results.append({
            "question": question,
            "expected_agent": expected_agent,
            "actual_agent": None,
            "routing_pass": False,
            "keyword_pass": False,
            "missing_keywords": expected_keywords,
            "response_time": round(elapsed, 2),
            "api_success": False,
            "error": str(error)
        })

# -----------------------------
# FINAL REPORT
# -----------------------------

total_tests = len(test_cases)

def percentage(value, total):
    return (value / total * 100) if total else 0

print("\n===================================")
print("         FINAL REPORT")
print("===================================")

print(f"Total Tests       : {total_tests}")
print(f"API Success       : {api_success}/{total_tests}")
print(f"Routing Accuracy  : {percentage(routing_passed, total_tests):.2f}%")
print(f"Keyword Coverage  : {percentage(keyword_passed, total_tests):.2f}%")
print(f"Total Time        : {total_time:.2f} seconds")

if total_tests:
    print(f"Average Time      : {total_time / total_tests:.2f} seconds")

print("===================================\n")

# -----------------------------
# SAVE REPORT
# -----------------------------

report_file = BASE_DIR / "evaluation_report.json"

with open(report_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

print(f"Detailed report saved to: {report_file}")
