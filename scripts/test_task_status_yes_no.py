"""Regression tests for routine yes/no status questions."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database import initialize_database
from services.chat_service import ask_question
from services.routine_service import mark_task_completed, mark_task_pending


def assert_starts(text: str, expected: str) -> None:
    if not text.strip().casefold().startswith(expected.casefold()):
        raise AssertionError(f"Expected {expected!r}, received: {text!r}")


def main() -> None:
    initialize_database()

    # Pending must produce No for completion-style questions.
    mark_task_pending("Read Newspaper")
    response = ask_question("do i read newspaper?", "en")
    print(response.summary)
    assert_starts(response.summary, "No")

    response = ask_question("DID I READ THE NEWSPAPER?", "en")
    print(response.summary)
    assert_starts(response.summary, "No")

    # Completed must produce Yes.
    mark_task_completed("Read Newspaper")
    response = ask_question("did i read newspaper?", "en")
    print(response.summary)
    assert_starts(response.summary, "Yes")

    # Existence questions are different from completion questions.
    mark_task_pending("Read Newspaper")
    response = ask_question("Is Read Newspaper in my routine?", "en")
    print(response.summary)
    assert_starts(response.summary, "Yes")

    # Breakfast uses the same recorded status logic.
    mark_task_pending("Breakfast")
    response = ask_question("Did I have breakfast?", "en")
    print(response.summary)
    assert_starts(response.summary, "No")

    mark_task_completed("Breakfast")
    response = ask_question("Did I have breakfast?", "en")
    print(response.summary)
    assert_starts(response.summary, "Yes")

    # Restore demo tasks to Pending after the test.
    mark_task_pending("Read Newspaper")
    mark_task_pending("Breakfast")

    print("TASK STATUS YES/NO TEST PASSED")


if __name__ == "__main__":
    main()
