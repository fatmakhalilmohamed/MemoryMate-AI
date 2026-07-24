"""Compatibility exports for the new rag package."""

from rag.vector_store import add_documents, delete_index, load_vector_store, search

__all__ = ["add_documents", "delete_index", "load_vector_store", "search"]
