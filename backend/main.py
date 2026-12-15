
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.graph import agentic_rag

app = FastAPI(
    title="Agentic RAG API",
    description="Multi-agent RAG system powered by LangGraph, Ollama and multiple databases.",
    version="1.0.0"
)

# Allow the future Streamlit frontend to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)


@app.get("/")
def home():
    return {
        "message": "Agentic RAG API is running!",
        "status": "online"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        result = agentic_rag.invoke({
            "question": request.question,
            "route": "",
            "documents": [],
            "answer": "",
            "verification": ""
        })

        sources = []

        for document in result.get("documents", []):
            sources.append({
                "source": document.metadata.get("source", "Unknown"),
                "page": document.metadata.get("page", "N/A")
            })

        return {
            "question": request.question,
            "answer": result.get("answer", ""),
            "agent": result.get("route", ""),
            "verification": result.get("verification", "N/A"),
            "sources": sources
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
