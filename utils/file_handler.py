"""Safe JSON and file-system helpers."""

from __future__ import annotations

import json
import os
import re
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any


class FileHandler:
    """Read and write project data files with predictable error handling."""

    @staticmethod
    def ensure_directory(directory: str | Path) -> Path:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def load_json(file_path: str | Path, default: Any = None) -> Any:
        """Load JSON and return a copy of ``default`` when the file is missing."""
        path = Path(file_path)
        fallback = {} if default is None else deepcopy(default)

        if not path.exists():
            return fallback

        try:
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {path.name}: {exc}") from exc
        except OSError as exc:
            raise OSError(f"Unable to read {path}: {exc}") from exc

    @staticmethod
    def save_json(file_path: str | Path, data: Any) -> None:
        """Atomically save JSON so interrupted writes do not corrupt user data."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                json.dump(data, temporary_file, indent=4, ensure_ascii=False)
                temporary_file.write("\n")
                temporary_name = temporary_file.name

            os.replace(temporary_name, path)
        except OSError as exc:
            if temporary_name:
                Path(temporary_name).unlink(missing_ok=True)
            raise OSError(f"Unable to save {path}: {exc}") from exc

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Remove path components and unsafe characters from an uploaded name."""
        basename = Path(filename).name.strip()
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", basename)
        safe_name = safe_name.lstrip(".")
        return safe_name or "document.pdf"

    @staticmethod
    def unique_path(directory: str | Path, filename: str) -> Path:
        """Return a non-conflicting path in ``directory``."""
        directory_path = FileHandler.ensure_directory(directory)
        safe_name = FileHandler.sanitize_filename(filename)
        candidate = directory_path / safe_name

        stem = candidate.stem
        suffix = candidate.suffix
        counter = 1
        while candidate.exists():
            candidate = directory_path / f"{stem}_{counter}{suffix}"
            counter += 1
        return candidate

    @staticmethod
    def list_files(directory: str | Path, suffix: str | None = None) -> list[Path]:
        path = Path(directory)
        if not path.exists():
            return []

        files = [item for item in path.iterdir() if item.is_file()]
        if suffix:
            normalized = suffix.lower()
            files = [item for item in files if item.suffix.lower() == normalized]
        return sorted(files, key=lambda item: item.name.lower())
