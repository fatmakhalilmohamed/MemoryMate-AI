"""Smoke tests for general case-insensitive yes/no understanding."""

from __future__ import annotations

from database import initialize_database
from services.chat_service import is_yes_no_question, resolve_direct_yes_no


def main() -> None:
    initialize_database()

    detection_cases = [
        "DID I TAKE ASPIRIN?",
        "did i finish breakfast?",
        "هل أخذت فيتامين د؟",
        "هل خلصت الإفطار؟",
        "Do I have an appointment?",
        "Am I 72 years old?",
        "Am I allergic to Penicillin?",
    ]

    for question in detection_cases:
        assert is_yes_no_question(question), question

    direct_cases = [
        ("Did I take Aspirin?", "en"),
        ("هل خلصت الإفطار؟", "ar"),
        ("Do I have an appointment?", "en"),
        ("Am I 72 years old?", "en"),
        ("Am I allergic to Penicillin?", "en"),
    ]

    for question, language in direct_cases:
        response = resolve_direct_yes_no(question, language)
        assert response is not None, question
        print(f"{question} -> {response.summary}")

    print("GENERAL YES/NO TEST PASSED")


if __name__ == "__main__":
    main()
