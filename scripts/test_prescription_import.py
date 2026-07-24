"""Smoke test for deterministic prescription medicine extraction."""

from __future__ import annotations

import argparse
from pathlib import Path

from services.prescription_import_service import (
    extract_medicines_from_pdf,
    extract_medicines_from_text,
)


SAMPLE_TEXT = """
Medication Schedule
Medicine
Dose and route
Time
Instructions
Status today
Donepezil
5 mg tablet by mouth
8:00 AM
Take after breakfast.
Taken
Vitamin D3
1000 IU tablet by mouth
1:00 PM
Take after lunch.
Pending
Aspirin
81 mg tablet by mouth
8:00 PM
Take after dinner.
Pending
Daily Routine Status
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", nargs="?", help="Optional readable prescription PDF path")
    args = parser.parse_args()

    if args.pdf:
        candidates = extract_medicines_from_pdf(Path(args.pdf))
    else:
        candidates = extract_medicines_from_text(SAMPLE_TEXT)

    for candidate in candidates:
        print(candidate)

    names = {str(candidate["name"]).casefold() for candidate in candidates}
    assert "donepezil" in names
    assert "vitamin d3" in names
    assert "aspirin" in names
    assert all(candidate.get("time") for candidate in candidates)

    print("PRESCRIPTION IMPORT TEST PASSED")


if __name__ == "__main__":
    main()
