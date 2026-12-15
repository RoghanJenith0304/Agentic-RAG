
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0
)


def classify_question(question: str) -> str:
    prompt = f"""
You are an intelligent AI question router.

Choose exactly ONE category.

DOCUMENT:
Questions about uploaded documents and their contents.

SQL:
Questions explicitly about the SQLite database,
SQL tables, SQL records, or relational database data.

MONGODB:
Questions explicitly about MongoDB, MongoDB collections,
NoSQL records, or the MongoDB products collection.

GENERAL:
Greetings, jokes, and unrelated general conversation.

Examples:
Question: What is Orange Valve Box?
Category: DOCUMENT

Question: How many records are in the SQLite database?
Category: SQL

Question: Show all products in MongoDB.
Category: MONGODB

Question: How many products are in the MongoDB collection?
Category: MONGODB

Question: Hello, how are you?
Category: GENERAL

Return ONLY one word:
DOCUMENT, SQL, MONGODB, or GENERAL.

USER QUESTION:
{question}

CATEGORY:
"""

    response = llm.invoke(prompt)
    result = response.content.strip().upper()

    print(f"[ROUTER DEBUG] Model returned: {result!r}")

    if "MONGODB" in result:
        return "mongodb"
    elif "DOCUMENT" in result:
        return "document"
    elif "SQL" in result:
        return "sql"
    else:
        return "general"
