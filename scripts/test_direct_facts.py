"""Smoke tests for direct factual patient questions."""

from __future__ import annotations

from database import initialize_database
from services.chat_service import (
    is_direct_answer_question,
    resolve_direct_factual,
)


def main() -> None:
    initialize_database()

    cases = [
        ("What is my blood type?", "en", "A+"),
        ("How old am I?", "en", "72"),
        ("Who is my doctor?", "en", "Mohamed"),
        ("What am I allergic to?", "en", "Penicillin"),
        ("ما فصيلة دمي؟", "ar", "A+"),
        ("متى موعدي القادم؟", "ar", "2026"),
    ]

    for question, language, expected in cases:
        assert is_direct_answer_question(question), question
        response = resolve_direct_factual(question, language)
        assert response is not None, question
        assert expected.casefold() in response.summary.casefold(), (
            question,
            response.summary,
        )
        print(f"{question} -> {response.summary}")

    print("DIRECT FACTS TEST PASSED")


if __name__ == "__main__":
    main()
