"""Offline educational face-similarity demo using OpenCV.

This feature is intentionally a classroom demonstration. It must not be used
for security, identity verification, diagnosis, or medical decisions.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from services.known_people_service import add_known_person, list_known_people
from utils.file_handler import FileHandler
from utils.settings import get_settings


class FaceRecognitionError(RuntimeError):
    """Raised when an uploaded image cannot be processed safely."""


@dataclass(frozen=True)
class FaceMatch:
    name: str
    relationship: str
    similarity: float
    matched: bool


def _load_cv2():
    try:
        import cv2
    except ImportError as error:
        raise FaceRecognitionError(
            "Face recognition needs OpenCV and NumPy. Install requirements.txt."
        ) from error
    return cv2


def _face_crop(image_path: Path) -> np.ndarray:
    cv2 = _load_cv2()
    image = cv2.imread(str(image_path))
    if image is None:
        raise FaceRecognitionError("The uploaded image could not be read.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )
    if len(faces) == 0:
        raise FaceRecognitionError("No clear frontal face was detected in the image.")

    x, y, width, height = max(faces, key=lambda item: item[2] * item[3])
    margin = int(max(width, height) * 0.12)
    x1 = max(0, x - margin)
    y1 = max(0, y - margin)
    x2 = min(gray.shape[1], x + width + margin)
    y2 = min(gray.shape[0], y + height + margin)
    return gray[y1:y2, x1:x2]


def create_face_embedding(image_path: Path) -> np.ndarray:
    """Create a small offline visual descriptor for the detected face."""

    cv2 = _load_cv2()
    face = _face_crop(image_path)
    face = cv2.equalizeHist(face)
    resized = cv2.resize(face, (48, 48), interpolation=cv2.INTER_AREA).astype(np.float32)
    resized = (resized - resized.mean()) / (resized.std() + 1e-6)

    histogram = cv2.calcHist([face], [0], None, [32], [0, 256]).flatten().astype(np.float32)
    histogram /= histogram.sum() + 1e-6

    embedding = np.concatenate([resized.flatten(), histogram]).astype(np.float32)
    norm = float(np.linalg.norm(embedding))
    if norm == 0:
        raise FaceRecognitionError("The face embedding was empty.")
    return embedding / norm


def register_known_person(name: str, relationship: str, uploaded_bytes: bytes, original_name: str) -> int:
    settings = get_settings()
    image_path = FileHandler.unique_path(settings.known_people_folder, original_name)
    image_path.write_bytes(uploaded_bytes)
    try:
        embedding = create_face_embedding(image_path)
    except Exception:
        image_path.unlink(missing_ok=True)
        raise

    embedding_path = settings.face_embeddings_folder / f"{image_path.stem}.npy"
    np.save(embedding_path, embedding)
    return add_known_person(name, relationship, str(image_path), str(embedding_path))


def recognize_person(uploaded_bytes: bytes, original_name: str) -> FaceMatch | None:
    settings = get_settings()
    temporary_path = FileHandler.unique_path(settings.upload_folder / "face_tests", original_name)
    temporary_path.write_bytes(uploaded_bytes)
    try:
        query = create_face_embedding(temporary_path)
    finally:
        temporary_path.unlink(missing_ok=True)

    best: FaceMatch | None = None
    for person in list_known_people():
        path = Path(str(person["embedding_path"]))
        if not path.is_file():
            continue
        known = np.load(path).astype(np.float32)
        if known.shape != query.shape:
            continue
        similarity = float(np.dot(query, known))
        candidate = FaceMatch(
            name=str(person["name"]),
            relationship=str(person["relationship"]),
            similarity=similarity,
            matched=similarity >= settings.face_match_threshold,
        )
        if best is None or candidate.similarity > best.similarity:
            best = candidate
    return best
