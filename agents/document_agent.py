
from langchain_ollama import ChatOllama
from retrieval.vector_search import search_documents

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0
)


def document_agent(state):
    question = state["question"]

    print("\n[DOCUMENT AGENT] Searching ChromaDB...")

    documents = search_documents(question, k=5)

    print(f"[DOCUMENT AGENT] Retrieved {len(documents)} chunks.")

    if not documents:
        return {
            "documents": [],
            "answer": "I couldn't find relevant information in your uploaded documents."
        }

    context = "\n\n".join(
        document.page_content for document in documents
    )

    prompt = f"""
You are a document question-answering agent.

Answer the user's question using ONLY the supplied document context.

Rules:
- Do not invent facts.
- Do not use outside knowledge.
- If the context does not contain the answer, say so.
- Give a clear and useful answer.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    print("[DOCUMENT AGENT] Generating answer...")

    response = llm.invoke(prompt)

    return {
        "documents": documents,
        "answer": response.content.strip()
    }
