"""Test case-insensitive yes/no medicine and task status detection."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from services.chat_service import (  # noqa: E402
    _medicine_status_response,
)


TEST_QUESTIONS = (
    "did i take vitamin d?",
    "DID I TAKE VITAMIN D?",
    "Did I take Vitamin D3?",
    "Have I had vit d?",
    "vitamin-d taken?",
    "did i take VITAMIND?",
    "Did I take Donepezil?",
    "DID I TAKE ASPIRIN?",
    "هل أخذت فيتامين د؟",
    "هل اخدت فيتامين دي؟",
)


def main() -> None:
    """Verify that every question is recognized without calling the LLM."""

    print("=" * 60)
    print("MEMORYMATE YES/NO CHAT TEST")
    print("=" * 60)

    for question in TEST_QUESTIONS:
        language = "ar" if any(
            "\u0600" <= character <= "\u06ff"
            for character in question
        ) else "en"

        response = _medicine_status_response(
            question,
            language,
        )

        if response is None:
            raise AssertionError(
                f"Question was not recognized: {question}"
            )

        print(f"PASS: {question}")
        print(f"      {response.summary}")

    print()
    print("YES/NO CHAT TEST PASSED")


if __name__ == "__main__":
    main()
