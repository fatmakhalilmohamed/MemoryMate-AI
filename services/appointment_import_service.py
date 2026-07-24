"""Extract appointment details from readable PDF files."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any

from pypdf import PdfReader


_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d %B %Y",
    "%d %b %Y",
    "%B %d, %Y",
    "%b %d, %Y",
    "%A, %d %B %Y",
    "%A, %B %d, %Y",
)


def _extract_pdf_text(
    path: Path,
) -> str:
    """Read all available text from a PDF."""

    reader = PdfReader(
        str(path)
    )

    pages: list[str] = []

    for page in reader.pages:
        text = page.extract_text() or ""

        if text.strip():
            pages.append(
                text.strip()
            )

    return "\n".join(
        pages
    )


def _normalize_date(
    value: str,
) -> str:
    """Convert a detected date to YYYY-MM-DD."""

    cleaned = " ".join(
        value.replace(
            ",",
            ", ",
        ).split()
    )

    for date_format in _DATE_FORMATS:
        try:
            return datetime.strptime(
                cleaned,
                date_format,
            ).strftime(
                "%Y-%m-%d"
            )

        except ValueError:
            continue

    return ""


def _normalize_time(
    value: str,
) -> str:
    """Convert a detected time to HH:MM AM/PM."""

    cleaned = " ".join(
        value.upper().split()
    )

    for time_format in (
        "%I:%M %p",
        "%I %p",
        "%H:%M",
    ):
        try:
            return datetime.strptime(
                cleaned,
                time_format,
            ).strftime(
                "%I:%M %p"
            )

        except ValueError:
            continue

    return ""


def _find_date(
    text: str,
) -> str:
    """Find the first recognizable appointment date."""

    patterns = (
        r"\b\d{4}-\d{1,2}-\d{1,2}\b",
        r"\b\d{1,2}/\d{1,2}/\d{4}\b",
        r"\b\d{1,2}-\d{1,2}-\d{4}\b",
        (
            r"\b(?:Monday|Tuesday|Wednesday|Thursday|"
            r"Friday|Saturday|Sunday),?\s+"
            r"\d{1,2}\s+"
            r"(?:January|February|March|April|May|June|"
            r"July|August|September|October|November|December)"
            r"\s+\d{4}\b"
        ),
        (
            r"\b\d{1,2}\s+"
            r"(?:January|February|March|April|May|June|"
            r"July|August|September|October|November|December)"
            r"\s+\d{4}\b"
        ),
        (
            r"\b(?:January|February|March|April|May|June|"
            r"July|August|September|October|November|December)"
            r"\s+\d{1,2},\s+\d{4}\b"
        ),
    )

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE,
        )

        if match:
            normalized = _normalize_date(
                match.group(0)
            )

            if normalized:
                return normalized

    return ""


def _find_time(
    text: str,
) -> str:
    """Find the first recognizable appointment time."""

    match = re.search(
        r"\b(?:[01]?\d|2[0-3]):[0-5]\d"
        r"(?:\s*[APap][Mm])?\b",
        text,
    )

    if not match:
        return ""

    return _normalize_time(
        match.group(0)
    )


def _find_location(
    lines: list[str],
) -> str:
    """Find an appointment location."""

    labels = (
        "location:",
        "place:",
        "clinic:",
        "hospital:",
        "center:",
        "laboratory:",
        "at:",
    )

    for line in lines:
        lowered = line.casefold()

        for label in labels:
            if label in lowered:
                index = lowered.find(
                    label
                )

                value = line[
                    index + len(label):
                ].strip(
                    " :-"
                )

                if value:
                    return value

    for line in lines:
        lowered = line.casefold()

        if any(
            word in lowered
            for word in (
                "hospital",
                "medical center",
                "clinic",
                "laboratory",
                "lab",
            )
        ):
            return line.strip()

    return ""


def _find_title(
    lines: list[str],
) -> str:
    """Find the real appointment name, not the section heading."""

    labelled_pattern = re.compile(
        r"^(?:appointment|title|visit|appointment title)"
        r"\s*[:=-]\s*(.+)$",
        flags=re.IGNORECASE,
    )

    # Prefer an explicitly labelled value:
    # Appointment: Memory Clinic Follow-up
    for line in lines:
        match = labelled_pattern.match(
            line
        )

        if match:
            value = match.group(
                1
            ).strip()

            if value.casefold() not in {
                "appointment",
                "medical appointment",
            }:
                return value

    keywords = (
        "check-up",
        "checkup",
        "consultation",
        "blood test",
        "follow-up",
        "follow up",
        "neurologist",
        "cardiologist",
        "memory clinic",
        "doctor visit",
    )

    for line in lines:
        normalized = line.casefold()

        if any(
            keyword in normalized
            for keyword in keywords
        ):
            return line.strip()

    return ""

def _appointment_section_lines(
    text: str,
) -> list[str]:
    """Return only the lines belonging to the appointment section."""

    lines = [
        " ".join(
            line.split()
        )
        for line in text.splitlines()
        if line.strip()
    ]

    start_index: int | None = None

    appointment_headings = {
        "appointment",
        "appointment details",
        "appointment information",
        "next appointment",
        "upcoming appointment",
    }

    for index, line in enumerate(
        lines
    ):
        normalized = line.strip().casefold()

        if normalized in appointment_headings:
            start_index = index + 1
            break

    if start_index is None:
        return []

    selected: list[str] = []

    for line in lines[
        start_index:
    ]:
        normalized = line.strip().casefold()

        if normalized.startswith(
            (
                "important:",
                "notes:",
                "medicine prescription",
                "medication prescription",
                "daily routine",
                "patient information",
            )
        ):
            break

        selected.append(
            line
        )

    return selected

def extract_appointment_from_pdf(
    path: Path,
) -> dict[str, Any] | None:
    """Extract one appointment from the appointment section only."""

    text = _extract_pdf_text(
        path
    )

    if not text.strip():
        return None

    appointment_lines = _appointment_section_lines(
        text
    )

    if not appointment_lines:
        return None

    appointment_text = "\n".join(
        appointment_lines
    )

    title = _find_title(
        appointment_lines
    )

    date_value = _find_date(
        appointment_text
    )

    time_value = _find_time(
        appointment_text
    )

    location = _find_location(
        appointment_lines
    )

    if not date_value:
        return None

    return {
        "title": title or "Medical Appointment",
        "date": date_value,
        "time": time_value or "09:00 AM",
        "location": location or "Not specified",
        "status": "Scheduled",
    }