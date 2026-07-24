"""PDF text extraction and chunking."""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from utils.settings import get_settings


class DocumentProcessingError(RuntimeError):
    pass


def load_pdf_pages(pdf_path: str | Path) -> list[Document]:
    path = Path(pdf_path)
    try:
        reader = PdfReader(str(path))
    except Exception as error:
        raise DocumentProcessingError(f"Could not open PDF: {path.name}") from error
    documents: list[Document] = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        text = text.strip()
        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={"source": path.name, "path": str(path), "page": page_number},
                )
            )
    if not documents:
        raise DocumentProcessingError("No readable text was found in the PDF.")
    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk"] = index
    return chunks
