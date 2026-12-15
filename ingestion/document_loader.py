
from pathlib import Path
import fitz
import pandas as pd

from docx import Document as DocxDocument
from langchain_core.documents import Document


SUPPORTED_FORMATS = {
    ".pdf", ".docx", ".txt", ".csv"
}


def load_document(file_path: str):
    path = Path(file_path)
    extension = path.suffix.lower()

    documents = []

    if extension == ".pdf":
        pdf = fitz.open(path)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if text:
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": path.name,
                            "page": page_number,
                            "type": "pdf"
                        }
                    )
                )

        pdf.close()

    elif extension == ".docx":
        doc = DocxDocument(path)

        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )

        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": path.name,
                        "type": "docx"
                    }
                )
            )

    elif extension == ".txt":
        text = path.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": path.name,
                        "type": "txt"
                    }
                )
            )

    elif extension == ".csv":
        dataframe = pd.read_csv(path).fillna("")

        for row_number, row in enumerate(
            dataframe.to_dict(orient="records"),
            start=1
        ):
            row_text = "\n".join(
                f"{column}: {value}"
                for column, value in row.items()
            )

            documents.append(
                Document(
                    page_content=row_text,
                    metadata={
                        "source": path.name,
                        "row": row_number,
                        "type": "csv"
                    }
                )
            )

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    return documents


def load_directory(directory: str):
    all_documents = []
    folder = Path(directory)

    for file_path in folder.iterdir():
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        print(f"Loading: {file_path.name}")

        try:
            documents = load_document(str(file_path))
            all_documents.extend(documents)

            print(f"  Extracted {len(documents)} sections")

        except Exception as error:
            print(f"  Failed: {error}")

    return all_documents
