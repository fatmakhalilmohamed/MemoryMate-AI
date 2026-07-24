"""Compatibility FAISS store wrapper."""

from rag.vector_store import add_documents, delete_index, load_vector_store, search


class FAISSStore:
    def create(self, documents):
        return add_documents(documents)
    def load(self):
        return load_vector_store()
    def similarity_search(self, query, k=4):
        return search(query, k)
    def delete(self):
        delete_index()
