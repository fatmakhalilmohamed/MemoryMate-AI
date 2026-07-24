"""Extract medicine candidates from readable prescription PDFs.

The extractor is deterministic and conservative. It only extracts records
from a clearly detected medicine section and never writes to SQLite directly.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader


_TIME_RE = re.compile(
    (
        r"\b(?:0?[1-9]|1[0-2]):[0-5]\d\s*(?:AM|PM)\b"
        r"|"
        r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b"
    ),
    flags=re.IGNORECASE,
)


_STATUS_VALUES = {
    "taken",
    "pending",
    "not taken",
    "completed",
    "missed",
    "scheduled",
    "تم أخذه",
    "معلق",
    "معلّق",
}


_HEADER_VALUES = {
    "medicine",
    "medication",
    "medicine name",
    "drug",
    "drug name",
    "dose",
    "dosage",
    "dose and route",
    "route",
    "time",
    "instructions",
    "instruction",
    "status",
    "status today",
    "today",
    "الدواء",
    "اسم الدواء",
    "الجرعة",
    "الوقت",
    "التعليمات",
    "الحالة",
}


_SECTION_STARTS = (
    "medicine prescription",
    "medication prescription",
    "prescription medication",
    "prescription medicines",
    "medicine schedule",
    "medication schedule",
    "prescribed medicines",
    "medications",
    "medicines",
    "جدول الأدوية",
    "وصفة الأدوية",
    "الأدوية الموصوفة",
    "الادوية",
    "الأدوية",
)


_SECTION_ENDS = (
    "appointment",
    "appointments",
    "appointment information",
    "appointment details",
    "next appointment",
    "upcoming appointment",
    "daily routine",
    "care notes",
    "patient profile",
    "follow-up appointment",
    "follow up appointment",
    "important",
    "notes",
    "signature",
    "doctor signature",
    "الموعد",
    "المواعيد",
    "الموعد القادم",
    "بيانات الموعد",
    "تفاصيل الموعد",
    "الروتين اليومي",
    "ملاحظات",
    "مهم",
    "التوقيع",
)


_INVALID_MEDICINE_NAMES = {
    "appointment",
    "appointments",
    "appointment information",
    "appointment details",
    "medical appointment",
    "document date",
    "date",
    "time",
    "location",
    "status",
    "scheduled",
    "important",
    "patient name",
    "patient id",
    "doctor",
    "prescription",
    "medicine prescription",
    "medication prescription",
    "memorymate demo medical document",
    "prescription and appointment information",
    "الموعد",
    "التاريخ",
    "المكان",
    "الحالة",
    "اسم المريض",
    "الطبيب",
}


def _clean_line(
    value: str,
) -> str:
    """Clean whitespace and table separators from one extracted line."""

    value = value.replace(
        "\u2022",
        " ",
    ).replace(
        "•",
        " ",
    )

    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip(
        " \t|:-"
    )


def _normal(
    value: str,
) -> str:
    """Return normalized text for comparison."""

    return re.sub(
        r"\s+",
        " ",
        value.casefold(),
    ).strip()


def _extract_text(
    pdf_path: str | Path,
) -> str:
    """Extract readable text from a PDF."""

    path = Path(
        pdf_path
    )

    try:
        reader = PdfReader(
            str(path)
        )

    except Exception as error:
        raise ValueError(
            f"Could not open PDF: {path.name}"
        ) from error

    pages: list[str] = []

    for page in reader.pages:
        try:
            text = page.extract_text() or ""

        except Exception:
            text = ""

        if text.strip():
            pages.append(
                text
            )

    if not pages:
        raise ValueError(
            "No readable text was found in the PDF."
        )

    return "\n".join(
        pages
    )


def _is_section_start(
    line: str,
) -> bool:
    """Return True when a line starts the medicine section."""

    normalized = _normal(
        line
    )

    return any(
        marker == normalized
        or normalized.startswith(
            f"{marker}:"
        )
        for marker in _SECTION_STARTS
    )


def _is_section_end(
    line: str,
) -> bool:
    """Return True when a line starts a non-medicine section."""

    normalized = _normal(
        line
    )

    return any(
        marker == normalized
        or normalized.startswith(
            f"{marker}:"
        )
        for marker in _SECTION_ENDS
    )


def _medicine_section_lines(
    text: str,
) -> list[str]:
    """Return only lines belonging to the medicine section."""

    lines = [
        _clean_line(
            line
        )
        for line in text.splitlines()
    ]

    lines = [
        line
        for line in lines
        if line
    ]

    start_index: int | None = None

    for index, line in enumerate(
        lines
    ):
        if _is_section_start(
            line
        ):
            start_index = index + 1
            break

    # Be conservative: without a clear medicine section,
    # do not parse the whole document as medicine data.
    if start_index is None:
        return []

    selected: list[str] = []

    for line in lines[
        start_index:
    ]:
        if _is_section_end(
            line
        ):
            break

        selected.append(
            line
        )

    return selected


def _canonical_time(
    value: str,
) -> str:
    """Return a consistent medicine time."""

    match = _TIME_RE.search(
        value
    )

    if not match:
        return value.strip()

    raw = re.sub(
        r"\s+",
        " ",
        match.group(0).upper(),
    ).strip()

    if re.search(
        r"\b(?:AM|PM)\b",
        raw,
    ):
        hour, rest = raw.split(
            ":",
            1,
        )

        return (
            f"{int(hour):02d}:"
            f"{rest}"
        )

    return raw


def _candidate_key(
    candidate: dict[str, Any],
) -> tuple[str, str]:
    """Return a normalized key for duplicate detection."""

    name = re.sub(
        r"[^a-z0-9\u0600-\u06ff]+",
        "",
        str(
            candidate.get(
                "name",
                "",
            )
        ).casefold(),
    )

    time_value = _canonical_time(
        str(
            candidate.get(
                "time",
                "",
            )
        )
    ).casefold()

    return (
        name,
        time_value,
    )


def _is_valid_medicine_name(
    value: object,
) -> bool:
    """Reject headings and appointment fields as medicine names."""

    name = _clean_line(
        str(
            value or ""
        )
    )

    normalized = _normal(
        name
    )

    if not normalized:
        return False

    if normalized in _HEADER_VALUES:
        return False

    if normalized in _INVALID_MEDICINE_NAMES:
        return False

    if _is_section_start(
        name
    ):
        return False

    if _is_section_end(
        name
    ):
        return False

    if _TIME_RE.fullmatch(
        name
    ):
        return False

    if re.fullmatch(
        r"\d{4}-\d{1,2}-\d{1,2}",
        name,
    ):
        return False

    if re.fullmatch(
        r"\d{1,2}[/-]\d{1,2}[/-]\d{4}",
        name,
    ):
        return False

    if normalized.startswith(
        (
            "date:",
            "time:",
            "location:",
            "status:",
            "appointment:",
            "document date:",
            "patient:",
            "doctor:",
            "important:",
        )
    ):
        return False

    return True


def _merge_unique(
    candidates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Remove invalid and duplicate candidates."""

    unique: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for candidate in candidates:
        if not _is_valid_medicine_name(
            candidate.get(
                "name"
            )
        ):
            continue

        time_value = str(
            candidate.get(
                "time",
                "",
            )
        ).strip()

        if not _TIME_RE.search(
            time_value
        ):
            continue

        key = _candidate_key(
            candidate
        )

        if (
            not key[0]
            or not key[1]
            or key in seen
        ):
            continue

        seen.add(
            key
        )

        unique.append(
            candidate
        )

    return unique


def _parse_labelled_blocks(
    lines: list[str],
) -> list[dict[str, Any]]:
    """Parse labelled medicine blocks inside the medicine section only."""

    results: list[dict[str, Any]] = []
    current: dict[str, str] = {}

    label_patterns = {
        "name": re.compile(
            (
                r"^(?:medicine|medication|drug|اسم الدواء)"
                r"\s*[:=-]\s*(.+)$"
            ),
            re.IGNORECASE,
        ),
        "dosage": re.compile(
            r"^(?:dose|dosage|الجرعة)\s*[:=-]\s*(.+)$",
            re.IGNORECASE,
        ),
        "time": re.compile(
            (
                r"^(?:time|scheduled time|الوقت)"
                r"\s*[:=-]\s*(.+)$"
            ),
            re.IGNORECASE,
        ),
        "instructions": re.compile(
            (
                r"^(?:instructions?|directions?|التعليمات)"
                r"\s*[:=-]\s*(.+)$"
            ),
            re.IGNORECASE,
        ),
        "source_status": re.compile(
            (
                r"^(?:status|status today|الحالة)"
                r"\s*[:=-]\s*(.+)$"
            ),
            re.IGNORECASE,
        ),
    }

    def flush() -> None:
        name = current.get(
            "name",
            "",
        ).strip()

        time_value = current.get(
            "time",
            "",
        ).strip()

        if (
            _is_valid_medicine_name(
                name
            )
            and _TIME_RE.search(
                time_value
            )
        ):
            results.append(
                {
                    "name": name,
                    "dosage": current.get(
                        "dosage",
                        "",
                    ).strip(),
                    "time": _canonical_time(
                        time_value
                    ),
                    "instructions": current.get(
                        "instructions",
                        "",
                    ).strip(),
                    "source_status": current.get(
                        "source_status",
                        "",
                    ).strip(),
                }
            )

        current.clear()

    for line in lines:
        if _is_section_end(
            line
        ):
            flush()
            break

        matched = False

        for field, pattern in label_patterns.items():
            match = pattern.match(
                line
            )

            if not match:
                continue

            if (
                field == "name"
                and current.get(
                    "name"
                )
            ):
                flush()

            current[
                field
            ] = match.group(
                1
            ).strip()

            matched = True
            break

        if (
            not matched
            and current.get(
                "instructions"
            )
        ):
            current[
                "instructions"
            ] = (
                f"{current['instructions']} "
                f"{line}"
            ).strip()

    flush()

    return results


def _parse_pipe_rows(
    lines: list[str],
) -> list[dict[str, Any]]:
    """Parse table rows where columns are separated by pipe characters."""

    results: list[dict[str, Any]] = []

    for line in lines:
        if "|" not in line:
            continue

        parts = [
            _clean_line(
                part
            )
            for part in line.split(
                "|"
            )
            if _clean_line(
                part
            )
        ]

        time_position = next(
            (
                index
                for index, part in enumerate(
                    parts
                )
                if _TIME_RE.search(
                    part
                )
            ),
            None,
        )

        if (
            time_position is None
            or time_position <= 0
        ):
            continue

        name = parts[0]

        if not _is_valid_medicine_name(
            name
        ):
            continue

        dosage = " ".join(
            parts[
                1:time_position
            ]
        ).strip()

        instructions = (
            parts[
                time_position + 1
            ]
            if len(
                parts
            ) > time_position + 1
            else ""
        )

        source_status = (
            parts[
                time_position + 2
            ]
            if len(
                parts
            ) > time_position + 2
            else ""
        )

        results.append(
            {
                "name": name,
                "dosage": dosage,
                "time": _canonical_time(
                    parts[
                        time_position
                    ]
                ),
                "instructions": instructions,
                "source_status": source_status,
            }
        )

    return results


def _parse_sequential_table(
    lines: list[str],
) -> list[dict[str, Any]]:
    """Parse table text extracted as one value per line."""

    filtered = [
        line
        for line in lines
        if _normal(
            line
        ) not in _HEADER_VALUES
        and not _normal(
            line
        ).startswith(
            "page "
        )
        and "|" not in line
    ]

    results: list[dict[str, Any]] = []
    index = 0

    while index < len(
        filtered
    ):
        name = filtered[
            index
        ]

        normalized_name = _normal(
            name
        )

        if (
            normalized_name in _STATUS_VALUES
            or _TIME_RE.fullmatch(
                name
            )
            or not _is_valid_medicine_name(
                name
            )
        ):
            index += 1
            continue

        cursor = index + 1
        before_time: list[str] = []

        while cursor < len(
            filtered
        ):
            current_line = filtered[
                cursor
            ]

            if _is_section_end(
                current_line
            ):
                break

            if _TIME_RE.search(
                current_line
            ):
                break

            if _normal(
                current_line
            ) in _STATUS_VALUES:
                break

            before_time.append(
                current_line
            )

            cursor += 1

            # A valid medicine time should be close to its name.
            if len(
                before_time
            ) > 3:
                break

        if (
            cursor >= len(
                filtered
            )
            or not _TIME_RE.search(
                filtered[
                    cursor
                ]
            )
        ):
            index += 1
            continue

        time_text = _canonical_time(
            filtered[
                cursor
            ]
        )

        cursor += 1

        after_time: list[str] = []
        source_status = ""

        while cursor < len(
            filtered
        ):
            current_line = filtered[
                cursor
            ]

            normalized_line = _normal(
                current_line
            )

            if _is_section_end(
                current_line
            ):
                break

            if normalized_line in _STATUS_VALUES:
                source_status = current_line
                cursor += 1
                break

            # Stop before accidentally swallowing the next medicine.
            lookahead = filtered[
                cursor:min(
                    cursor + 4,
                    len(
                        filtered
                    ),
                )
            ]

            upcoming_time = any(
                _TIME_RE.search(
                    item
                )
                for item in lookahead[
                    1:
                ]
            )

            if (
                after_time
                and upcoming_time
            ):
                break

            after_time.append(
                current_line
            )

            cursor += 1

            if len(
                after_time
            ) > 3:
                break

        dosage = " ".join(
            before_time
        ).strip()

        instructions = " ".join(
            after_time
        ).strip()

        results.append(
            {
                "name": name,
                "dosage": dosage,
                "time": time_text,
                "instructions": instructions,
                "source_status": source_status,
            }
        )

        index = max(
            cursor,
            index + 1,
        )

    return results


def extract_medicines_from_text(
    text: str,
) -> list[dict[str, Any]]:
    """Return medicine candidates from the medicine section only."""

    medicine_lines = _medicine_section_lines(
        text
    )

    if not medicine_lines:
        return []

    labelled = _parse_labelled_blocks(
        medicine_lines
    )

    pipe_rows = _parse_pipe_rows(
        medicine_lines
    )

    sequential_rows = _parse_sequential_table(
        medicine_lines
    )

    return _merge_unique(
        labelled
        + pipe_rows
        + sequential_rows
    )


def extract_medicines_from_text(
    text: str,
) -> list[dict[str, Any]]:
    """Return medicine candidates from the medicine section only."""

    medicine_lines = _medicine_section_lines(
        text
    )

    if not medicine_lines:
        return []

    # First, try clearly labelled medicine records such as:
    # Medicine: Rivastigmine
    # Dose: 3 mg
    # Time: 05:30 PM
    labelled = _parse_labelled_blocks(
        medicine_lines
    )

    # Do not run the table parser when labelled records were found.
    # Running both parsers caused the same medicine to be imported twice.
    if labelled:
        return _merge_unique(
            labelled
        )

    pipe_rows = _parse_pipe_rows(
        medicine_lines
    )

    if pipe_rows:
        return _merge_unique(
            pipe_rows
        )

    sequential_rows = _parse_sequential_table(
        medicine_lines
    )

    return _merge_unique(
        sequential_rows
    )
def extract_medicines_from_pdf(
    pdf_path: str | Path,
) -> list[dict[str, Any]]:
    """Extract medicine previews from a readable PDF."""

    text = _extract_text(
        pdf_path
    )

    return extract_medicines_from_text(
        text
    )