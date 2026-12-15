
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0
)


def verify_answer(state):
    answer = state["answer"]
    documents = state["documents"]

    print("\n[VERIFIER] Checking answer against evidence...")

    if not documents:
        return {
            "verification": "NO_EVIDENCE"
        }

    context = "\n\n".join(
        document.page_content for document in documents
    )

    prompt = f"""
You are a strict factual answer verifier.

Check whether the answer is supported by the document context.

Return exactly one of these labels:
SUPPORTED
UNSUPPORTED

SUPPORTED means the answer's factual claims are
supported by the supplied context.

UNSUPPORTED means the answer contains unsupported
or contradictory factual claims.

DOCUMENT CONTEXT:
{context}

GENERATED ANSWER:
{answer}

VERIFICATION:
"""

    response = llm.invoke(prompt)
    result = response.content.strip().upper()

    print(f"[VERIFIER] Model result: {result!r}")

    if result.startswith("SUPPORTED"):
        return {
            "verification": "SUPPORTED"
        }

    return {
        "verification": "UNSUPPORTED",
        "answer": (
            "I couldn't verify the generated answer "
            "against the retrieved documents. "
            "Please try rephrasing your question."
        )
    }
