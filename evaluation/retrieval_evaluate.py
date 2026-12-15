
from retrieval.vector_search import search_documents
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEST_FILE = BASE_DIR / "test_questions.json"

with open(TEST_FILE, "r", encoding="utf-8") as file:
    tests = json.load(file)

print("\n===================================")
print("   RETRIEVAL QUALITY EVALUATION")
print("===================================\n")

total_keywords = 0
found_keywords = 0
successful_retrievals = 0

for test in tests:

    # Only document questions use ChromaDB retrieval
    if test["expected_agent"] != "document":
        continue

    question = test["question"]
    expected_keywords = test.get("expected_keywords", [])

    print(f"Question: {question}")
    print("-" * 50)

    documents = search_documents(question, k=5)

    retrieved_text = "\n".join(
        doc.page_content for doc in documents
    ).lower()

    if documents:
        successful_retrievals += 1

    missing = []

    for keyword in expected_keywords:
        total_keywords += 1

        if keyword.lower() in retrieved_text:
            found_keywords += 1
        else:
            missing.append(keyword)

    print(f"Retrieved chunks: {len(documents)}")
    print(f"Expected keywords: {expected_keywords}")
    print(f"Missing keywords: {missing}")

    print(
        "Retrieval: ",
        "PASS" if documents else "FAIL"
    )

    print()

# Final report
print("===================================")
print("       RETRIEVAL REPORT")
print("===================================")

if total_keywords:
    coverage = found_keywords / total_keywords * 100
else:
    coverage = 0

print(f"Keywords found: {found_keywords}/{total_keywords}")
print(f"Keyword coverage: {coverage:.2f}%")

print(
    f"Successful retrievals: {successful_retrievals}"
)

print("===================================\n")
