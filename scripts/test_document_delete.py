"""Smoke test for deleting one indexed PDF record and upload file."""

from __future__ import annotations

from database import initialize_database
from services.document_service import (
    get_document,
    record_document,
)
from utils.settings import get_settings


def main() -> None:
    initialize_database()

    upload_folder = get_settings().upload_folder
    upload_folder.mkdir(parents=True, exist_ok=True)

    test_path = upload_folder / "delete_document_test.pdf"
    test_path.write_bytes(b"%PDF-1.4\n% test file\n")

    document_id = record_document(
        filename=test_path.name,
        stored_path=str(test_path.resolve()),
        chunk_count=2,
        status="indexed",
    )

    # Import the module so its FAISS function can be replaced only for
    # this safe database-and-file smoke test.
    import rag.service as rag_service

    original_delete = rag_service.delete_documents_by_source

    try:
        rag_service.delete_documents_by_source = (
            lambda **_: 2
        )

        result = rag_service.delete_document(document_id)
    finally:
        rag_service.delete_documents_by_source = original_delete

    assert result["found"] is True
    assert result["deleted_chunks"] == 2
    assert result["record_deleted"] is True
    assert result["file_deleted"] is True
    assert get_document(document_id) is None
    assert not test_path.exists()

    print("DOCUMENT DELETE TEST PASSED")


if __name__ == "__main__":
    main()
