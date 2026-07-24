"""Persistent FAISS index management."""

from __future__ import annotations

import shutil
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from ai.embeddings import get_embeddings
from utils.settings import get_settings


def index_exists() -> bool:
    """Return whether the persisted FAISS files exist."""

    path = get_settings().vector_db_path
    return (
        (path / "index.faiss").is_file()
        and (path / "index.pkl").is_file()
    )


def load_vector_store() -> FAISS | None:
    """Load the persisted FAISS store when available."""

    if not index_exists():
        return None

    return FAISS.load_local(
        str(get_settings().vector_db_path),
        get_embeddings(),
        allow_dangerous_deserialization=True,
    )


def add_documents(documents: list[Document]) -> FAISS:
    """Add chunks and persist the updated FAISS store."""

    if not documents:
        raise ValueError("No document chunks were supplied.")

    store = load_vector_store()

    if store is None:
        store = FAISS.from_documents(
            documents,
            get_embeddings(),
        )
    else:
        store.add_documents(documents)

    store.save_local(str(get_settings().vector_db_path))
    return store


def search(query: str, k: int) -> list[Document]:
    """Return the most relevant indexed chunks."""

    store = load_vector_store()

    if store is None:
        return []

    return store.similarity_search(query, k=k)


def _normalized_path(value: object) -> str:
    """Normalize a metadata path for safe comparisons."""

    text = str(value or "").strip()

    if not text:
        return ""

    try:
        return str(Path(text).resolve(strict=False)).casefold()
    except (OSError, RuntimeError):
        return text.casefold()


def delete_documents_by_source(
    *,
    source: str,
    stored_path: str,
) -> int:
    """Delete only chunks belonging to one uploaded PDF.

    Chunks are matched using both the original filename and the full
    stored path saved in document metadata. The updated index remains
    usable for every other uploaded PDF.
    """

    store = load_vector_store()

    if store is None:
        return 0

    normalized_source = str(source or "").strip().casefold()
    normalized_stored_path = _normalized_path(stored_path)
    matching_ids: list[str] = []

    for docstore_id in list(
        store.index_to_docstore_id.values()
    ):
        document = store.docstore.search(docstore_id)

        if not isinstance(document, Document):
            continue

        metadata_source = str(
            document.metadata.get("source", "")
        ).strip().casefold()

        metadata_path = _normalized_path(
            document.metadata.get("path", "")
        )

        same_path = bool(
            normalized_stored_path
            and metadata_path == normalized_stored_path
        )

        same_source = bool(
            normalized_source
            and metadata_source == normalized_source
        )

        if same_path or same_source:
            matching_ids.append(str(docstore_id))

    if not matching_ids:
        return 0

    total_chunks = len(store.index_to_docstore_id)

    # Deleting the entire store through FAISS.delete can leave an empty
    # index that is less reliable to reload, so remove its files instead.
    if len(matching_ids) >= total_chunks:
        delete_index()
        return len(matching_ids)

    store.delete(ids=matching_ids)
    store.save_local(str(get_settings().vector_db_path))

    return len(matching_ids)


def delete_index() -> None:
    """Delete the complete persisted FAISS knowledge base."""

    shutil.rmtree(
        get_settings().vector_db_path,
        ignore_errors=True,
    )
