"""Compatibility service wrapping the new RAG package."""

from rag.service import clear_knowledge_base, index_pdf, retrieve_context, retrieve_documents


def upload_document(pdf_path: str) -> int:
    return index_pdf(pdf_path)


def search_documents(question: str):
    return retrieve_documents(question)

__all__ = ["upload_document", "search_documents", "retrieve_context", "clear_knowledge_base"]
