
from pathlib import Path
import hashlib

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter


VECTOR_DIRECTORY = "./vector_db"

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://localhost:11434"
)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)


def get_vector_store():
    return Chroma(
        collection_name="agentic_knowledge",
        embedding_function=embeddings,
        persist_directory=VECTOR_DIRECTORY
    )


def index_documents(documents):
    if not documents:
        print("No documents found.")
        return

    chunks = splitter.split_documents(documents)

    vector_store = get_vector_store()

    ids = []

    for index, chunk in enumerate(chunks):
        content = (
            f"{chunk.metadata.get('source', '')}:"
            f"{chunk.metadata.get('page', '')}:"
            f"{chunk.metadata.get('row', '')}:"
            f"{index}:"
            f"{chunk.page_content}"
        )

        ids.append(
            hashlib.sha256(
                content.encode("utf-8")
            ).hexdigest()
        )

    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    print(f"Indexed {len(chunks)} chunks successfully.")


def search_documents(question: str, k: int = 5):
    vector_store = get_vector_store()

    return vector_store.similarity_search(
        question,
        k=k
    )
