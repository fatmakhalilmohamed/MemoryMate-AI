"""Small transparent metrics for the project evaluation report."""

from __future__ import annotations


def keyword_coverage(answer: str, keywords: list[str]) -> float:
    if not answer or not keywords:
        return 0.0
    lowered = answer.lower()
    return round(sum(keyword.lower() in lowered for keyword in keywords) / len(keywords), 2)


def non_empty_fields(response) -> float:
    fields = [response.medicine, response.next_task, response.summary, response.recommendations]
    return round(sum(bool(value) for value in fields) / len(fields), 2)
