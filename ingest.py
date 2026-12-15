
from ingestion.document_loader import load_directory
from retrieval.vector_search import index_documents

UPLOAD_DIRECTORY = "./uploads"


def main():
    print("\n=== AGENTIC RAG: DOCUMENT INGESTION ===")

    documents = load_directory(UPLOAD_DIRECTORY)

    print(f"\nTotal sections extracted: {len(documents)}")

    if not documents:
        print("No supported documents found.")
        return

    index_documents(documents)

    print("\nDocument ingestion completed!")


if __name__ == "__main__":
    main()