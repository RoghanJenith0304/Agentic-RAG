
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import os

load_dotenv(override=True)

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

try:
    response = llm.invoke("Reply with: API CONNECTION SUCCESSFUL")
    print(response.content)
except Exception as e:
    print("API ERROR:", e)
