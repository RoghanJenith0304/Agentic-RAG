
import json
from langchain_ollama import ChatOllama
from database.mongodb_connection import get_mongodb_database

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0
)

ALLOWED_FIELDS = {"name", "category", "price", "stock"}
ALLOWED_OPERATORS = {"$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$in"}


def generate_mongodb_query(question):
    prompt = f"""
You are a MongoDB query generator.

The collection is named products.

Available fields:
- name (string)
- category (string)
- price (number)
- stock (number)

Return ONLY valid JSON with this structure:

{{
  "operation": "find",
  "filter": {{"category": "Electronics"}},
  "limit": 20
}}

Rules:
- operation must be "find" or "count".
- filter must be a MongoDB filter object.
- Use only the available fields.
- Use only read-only queries.
- Never generate insert, update, delete, drop, or aggregate operations.
- Maximum limit is 50.
- For count, return operation "count".
- Do not use Markdown code fences.

USER QUESTION:
{question}

JSON:
"""

    response = llm.invoke(prompt)
    return json.loads(response.content.strip())


def validate_filter(query_filter):
    if not isinstance(query_filter, dict):
        raise ValueError("Filter must be a JSON object.")

    for field, value in query_filter.items():
        if field not in ALLOWED_FIELDS:
            raise ValueError(f"Field not allowed: {field}")

        if isinstance(value, dict):
            for operator, operand in value.items():
                if operator not in ALLOWED_OPERATORS:
                    raise ValueError(f"Operator not allowed: {operator}")

                if operator == "$in":
                    if not isinstance(operand, list):
                        raise ValueError("$in requires a list.")
                elif isinstance(operand, (dict, list)):
                    raise ValueError("Invalid filter value.")

        elif isinstance(value, (dict, list)):
            raise ValueError("Invalid filter value.")


def mongodb_agent(state):
    question = state["question"]

    print("\n[MONGODB AGENT] Connecting to MongoDB...")

    client, db = get_mongodb_database()

    try:
        collection = db["products"]

        print("[MONGODB AGENT] Generating query...")

        query = generate_mongodb_query(question)

        operation = query.get("operation")
        query_filter = query.get("filter", {})
        limit = query.get("limit", 20)

        if operation not in {"find", "count"}:
            raise ValueError("Unsupported MongoDB operation.")

        validate_filter(query_filter)

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer.")

        limit = max(1, min(limit, 50))

        print(f"[MONGODB AGENT] Operation: {operation}")
        print(f"[MONGODB AGENT] Filter: {query_filter}")

        if operation == "count":
            result = collection.count_documents(query_filter)
            result_text = f"Matching document count: {result}"

        else:
            documents = list(
                collection.find(query_filter, {"_id": 0}).limit(limit)
            )

            result_text = json.dumps(documents, indent=2)

            if not documents:
                result_text = "No matching documents found."

        answer_prompt = f"""
Answer the user's question using ONLY these MongoDB results.

USER QUESTION:
{question}

DATABASE RESULTS:
{result_text}

Do not invent records or information.
Explain the result clearly.
"""

        print("[MONGODB AGENT] Generating answer...")

        response = llm.invoke(answer_prompt)

        return {
            "answer": response.content.strip(),
            "documents": []
        }

    except Exception as error:
        print(f"[MONGODB AGENT ERROR] {error}")

        return {
            "answer": f"MongoDB query failed: {error}",
            "documents": []
        }

    finally:
        client.close()
