
from agents.graph import agentic_rag


def ask_question(question: str):
    result = agentic_rag.invoke({
        "question": question,
        "route": "",
        "documents": [],
        "answer": "",
        "verification": ""
    })

    print("\n=== AI ANSWER ===")
    print(result["answer"])

    print("\n=== ROUTED AGENT ===")
    print(result["route"].upper())

    if result["route"] == "document":
        print("\n=== VERIFICATION ===")
        print(result["verification"])

    if result["documents"]:
        print("\n=== RETRIEVED SOURCES ===")

        for document in result["documents"]:
            print(
                f"- {document.metadata.get('source')} "
                f"(page: {document.metadata.get('page', 'N/A')})"
            )


if __name__ == "__main__":
    print("\n=== AGENTIC RAG: SPECIALIZED AGENTS ===")

    while True:
        question = input("\nAsk a question (or type exit): ")

        if question.lower() == "exit":
            break

        ask_question(question)
