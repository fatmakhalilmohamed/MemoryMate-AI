"""High-level PDF indexing and retrieval service."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from rag.document_processor import (
    load_pdf_pages,
    split_documents,
)
from rag.vector_store import (
    add_documents,
    delete_documents_by_source,
    delete_index,
    search,
)
from services.document_service import (
    delete_document_record,
    get_document,
    record_document,
)
from utils.settings import get_settings


def index_pdf(pdf_path: str | Path) -> int:
    """Extract, chunk, index, and record one PDF."""

    path = Path(pdf_path).resolve()
    chunks = split_documents(load_pdf_pages(path))
    add_documents(chunks)
    record_document(
        path.name,
        str(path),
        len(chunks),
        "indexed",
    )
    return len(chunks)


def retrieve_documents(question: str):
    """Return relevant chunks for one question."""

    cleaned = question.strip()

    if not cleaned:
        return []

    return search(
        cleaned,
        get_settings().retrieval_k,
    )


def retrieve_context(question: str) -> str:
    """Format retrieved chunks as prompt context."""

    documents = retrieve_documents(question)

    if not documents:
        return ""

    sections = []

    for index, document in enumerate(
        documents,
        start=1,
    ):
        source = document.metadata.get(
            "source",
            "document",
        )
        page = document.metadata.get("page", "?")

        sections.append(
            f"[Source {index}: {source}, page {page}]\n"
            f"{document.page_content.strip()}"
        )

    return "\n\n".join(sections)


def _delete_uploaded_file(stored_path: str) -> bool:
    """Delete a physical PDF only when it is inside uploads/."""

    path = Path(stored_path).resolve(strict=False)
    upload_folder = get_settings().upload_folder.resolve(
        strict=False
    )

    try:
        path.relative_to(upload_folder)
    except ValueError:
        # Never delete arbitrary files outside the project upload folder.
        return False

    if not path.is_file():
        return False

    path.unlink()
    return True


def delete_document(document_id: int) -> dict[str, Any]:
    """Delete one PDF from FAISS, SQLite, and uploads/.

    Medicines that the user previously confirmed are intentionally kept
    in SQLite because they are independent application records.
    """

    document = get_document(document_id)

    if document is None:
        return {
            "found": False,
            "filename": "",
            "deleted_chunks": 0,
            "record_deleted": False,
            "file_deleted": False,
        }

    filename = str(document.get("filename", ""))
    stored_path = str(document.get("stored_path", ""))

    deleted_chunks = delete_documents_by_source(
        source=filename,
        stored_path=stored_path,
    )

    record_deleted = delete_document_record(
        document_id
    )

    file_deleted = _delete_uploaded_file(stored_path)

    return {
        "found": True,
        "filename": filename,
        "deleted_chunks": deleted_chunks,
        "record_deleted": record_deleted,
        "file_deleted": file_deleted,
    }


def clear_knowledge_base() -> None:
    """Clear every FAISS document record without deleting medicines."""

    delete_index()

    from database.connection import database_connection

    with database_connection() as connection:
        connection.execute("DELETE FROM documents")
