
import requests
import time
import json
from pathlib import Path

API_URL = "http://127.0.0.1:8000/ask"

BASE_DIR = Path(__file__).resolve().parent
TEST_FILE = BASE_DIR / "test_questions.json"

with open(TEST_FILE, "r", encoding="utf-8") as file:
    tests = json.load(file)

print("\n===================================")
print("     PERFORMANCE EVALUATION")
print("===================================\n")

results = []

for test in tests:
    question = test["question"]

    print(f"Question: {question}")
    print("-" * 50)

    start_time = time.perf_counter()

    try:
        response = requests.post(
            API_URL,
            json={"question": question},
            timeout=300
        )

        response.raise_for_status()

        elapsed = time.perf_counter() - start_time
        result = response.json()

        agent = result.get("agent", "unknown")

        results.append({
            "question": question,
            "agent": agent,
            "response_time_seconds": round(elapsed, 2),
            "status": "SUCCESS"
        })

        print(f"Agent: {agent.upper()}")
        print(f"Response time: {elapsed:.2f} seconds")
        print("Status: SUCCESS")

    except requests.exceptions.RequestException as error:
        elapsed = time.perf_counter() - start_time

        results.append({
            "question": question,
            "agent": test["expected_agent"],
            "response_time_seconds": round(elapsed, 2),
            "status": "FAILED",
            "error": str(error)
        })

        print(f"Status: FAILED")
        print(f"Error: {error}")

    print()

successful = [
    item for item in results
    if item["status"] == "SUCCESS"
]

print("===================================")
print("       PERFORMANCE REPORT")
print("===================================")

if successful:
    average_time = sum(
        item["response_time_seconds"]
        for item in successful
    ) / len(successful)

    fastest = min(
        successful,
        key=lambda item: item["response_time_seconds"]
    )

    slowest = max(
        successful,
        key=lambda item: item["response_time_seconds"]
    )

    print(f"Successful tests: {len(successful)}/{len(tests)}")
    print(f"Average response time: {average_time:.2f} seconds")
    print(f"Fastest agent: {fastest['agent'].upper()} "
          f"({fastest['response_time_seconds']:.2f}s)")
    print(f"Slowest agent: {slowest['agent'].upper()} "
          f"({slowest['response_time_seconds']:.2f}s)")
else:
    print("No successful tests.")

print("===================================")

report_file = BASE_DIR / "performance_report.json"

with open(report_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

print(f"\nReport saved to: {report_file}")
