"""Retrieval-augmented generation package."""

from rag.service import clear_knowledge_base, index_pdf, retrieve_context

__all__ = ["clear_knowledge_base", "index_pdf", "retrieve_context"]
