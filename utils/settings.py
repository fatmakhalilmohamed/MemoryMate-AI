"""Central configuration and project path resolution."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / "config.env"
load_dotenv(ENV_FILE, override=False)


def _path(name: str, default: str) -> Path:
    raw = os.getenv(name, default).strip()
    candidate = Path(raw).expanduser()
    return candidate.resolve() if candidate.is_absolute() else (PROJECT_ROOT / candidate).resolve()


def _int(name: str, default: int, minimum: int = 1) -> int:
    try:
        value = int(os.getenv(name, str(default)).strip())
    except (TypeError, ValueError):
        return default
    return value if value >= minimum else default


def _float(name: str, default: float, minimum: float = 0.0) -> float:
    try:
        value = float(os.getenv(name, str(default)).strip())
    except (TypeError, ValueError):
        return default
    return value if value >= minimum else default


@dataclass(frozen=True, slots=True)
class Settings:
    app_title: str
    app_port: int
    default_language: str
    max_upload_mb: int
    database_path: Path
    patient_data: Path
    medicine_data: Path
    routine_data: Path
    appointment_data: Path
    upload_folder: Path
    known_people_folder: Path
    face_embeddings_folder: Path
    vector_db_path: Path
    embedding_model: str
    embedding_device: str
    chunk_size: int
    chunk_overlap: int
    retrieval_k: int
    face_match_threshold: float

    def ensure_runtime_directories(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.upload_folder.mkdir(parents=True, exist_ok=True)
        self.known_people_folder.mkdir(parents=True, exist_ok=True)
        self.face_embeddings_folder.mkdir(parents=True, exist_ok=True)
        self.vector_db_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    language = os.getenv("DEFAULT_LANGUAGE", "en").strip().lower()
    if language not in {"en", "ar"}:
        language = "en"
    settings = Settings(
        app_title=os.getenv("APP_TITLE", "MemoryMate AI Lite").strip() or "MemoryMate AI Lite",
        app_port=_int("APP_PORT", 8501),
        default_language=language,
        max_upload_mb=_int("MAX_UPLOAD_MB", 10),
        database_path=_path("DATABASE_PATH", "data/memorymate.db"),
        patient_data=_path("PATIENT_DATA", "data/patient_profile.json"),
        medicine_data=_path("MEDICINE_DATA", "data/medicines.json"),
        routine_data=_path("ROUTINE_DATA", "data/routine.json"),
        appointment_data=_path("APPOINTMENT_DATA", "data/appointments.json"),
        upload_folder=_path("UPLOAD_FOLDER", "uploads"),
        known_people_folder=_path("KNOWN_PEOPLE_FOLDER", "data/known_people"),
        face_embeddings_folder=_path("FACE_EMBEDDINGS_FOLDER", "data/face_embeddings"),
        vector_db_path=_path("VECTOR_DB_PATH", "vectorstore/faiss_index"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2").strip(),
        embedding_device=os.getenv("EMBEDDING_DEVICE", "cpu").strip().lower(),
        chunk_size=_int("CHUNK_SIZE", 700, minimum=100),
        chunk_overlap=_int("CHUNK_OVERLAP", 120, minimum=0),
        retrieval_k=_int("RETRIEVAL_K", 3),
        face_match_threshold=_float("FACE_MATCH_THRESHOLD", 0.72),
    )
    settings.ensure_runtime_directories()
    return settings
