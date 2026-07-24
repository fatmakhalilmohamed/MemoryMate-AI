"""Compatibility wrapper around rag.document_processor."""

from rag.document_processor import split_documents


class TextSplitter:
    def split_documents(self, documents):
        return split_documents(documents)
