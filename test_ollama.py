
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
import os

load_dotenv()

model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
base_url = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

llm = ChatOllama(
    model=model,
    base_url=base_url,
    temperature=0
)

print("Testing local AI...")

response = llm.invoke(
    "Say: Agentic RAG local AI connected successfully!"
)

print("\nAI RESPONSE:")
print(response.content)
