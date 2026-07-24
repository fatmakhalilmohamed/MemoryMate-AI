"""Compatibility wrapper around rag.document_processor."""

from rag.document_processor import load_pdf_pages


class DocumentLoader:
    def load_pdf(self, path):
        return load_pdf_pages(path)
