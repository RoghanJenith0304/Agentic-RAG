
import re
from langchain_ollama import ChatOllama
from database.sql_connection import (
    get_connection,
    get_database_schema
)

llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0
)


def generate_sql(question, schema):
    prompt = f"""
You are an SQLite query generator.

Generate ONE read-only SQLite SELECT query
that answers the user's question.

Rules:
- Only generate SELECT or WITH queries.
- Use only tables and columns in the schema.
- Never generate INSERT, UPDATE, DELETE, DROP,
  ALTER, CREATE, ATTACH, or PRAGMA.
- Return ONLY the SQL query.
- Do not use Markdown code fences.
- Do not invent tables or columns.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

SQL QUERY:
"""

    response = llm.invoke(prompt)
    return response.content.strip()


def validate_sql(query):
    query = query.strip()

    # Remove optional Markdown fences.
    query = re.sub(r"^```(?:sql)?\s*", "", query, flags=re.IGNORECASE)
    query = re.sub(r"\s*```$", "", query)

    # Permit one optional trailing semicolon, but no
    # multiple SQL statements.
    query = query.rstrip()
    if query.endswith(";"):
        query = query[:-1].rstrip()

    if ";" in query:
        raise ValueError("Multiple SQL statements are not allowed.")

    if not re.match(r"^(SELECT|WITH)\b", query, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    forbidden = re.compile(
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
        r"REPLACE|ATTACH|DETACH|PRAGMA|VACUUM)\b",
        re.IGNORECASE
    )

    if forbidden.search(query):
        raise ValueError("Unsafe SQL operation detected.")

    return query


def sql_agent(state):
    question = state["question"]

    print("\n[SQL AGENT] Reading database schema...")

    try:
        schema = get_database_schema()

        print("[SQL AGENT] Generating SQL query...")

        query = generate_sql(question, schema)
        query = validate_sql(query)

        print(f"[SQL AGENT] Generated SQL: {query}")
        print("[SQL AGENT] Executing read-only query...")

        connection = get_connection()

        try:
            cursor = connection.execute(query)
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
        finally:
            connection.close()

        if not rows:
            result_text = "The query returned no records."
        else:
            result_text = "\n".join(
                str(dict(row)) for row in rows
            )

        answer_prompt = f"""
Answer the user's question using only these SQL results.

USER QUESTION:
{question}

SQL QUERY:
{query}

SQL RESULTS:
{result_text}

Explain the result clearly. Do not invent information.
"""

        response = llm.invoke(answer_prompt)

        return {
            "answer": response.content.strip(),
            "documents": []
        }

    except Exception as error:
        print(f"[SQL AGENT ERROR] {error}")

        return {
            "answer": (
                "I couldn't complete the database query. "
                f"Reason: {error}"
            ),
            "documents": []
        }
