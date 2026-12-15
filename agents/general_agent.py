
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0.7
)


def general_agent(state):
    question = state["question"]

    print("\n[GENERAL AGENT] Handling general conversation...")

    response = llm.invoke(
        f"Answer the user's question clearly and helpfully:\n\n{question}"
    )

    return {
        "answer": response.content.strip(),
        "documents": []
    }
