"""Run a small end-to-end evaluation and save evaluation/results.csv."""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path

from evaluation.metrics import keyword_coverage, non_empty_fields
from services.chat_service import ask_question

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    cases = json.loads((ROOT / "evaluation/test_cases.json").read_text(encoding="utf-8"))
    results = []
    for case in cases:
        started = time.perf_counter()
        try:
            response = ask_question(case["question"], case.get("language", "en"))
            error = ""
            answer = response.summary
            structured_score = non_empty_fields(response)
        except Exception as exc:
            error = str(exc)
            answer = ""
            structured_score = 0.0
        results.append({
            "question": case["question"],
            "answer": answer,
            "language": case.get("language", "en"),
            "keyword_coverage": keyword_coverage(answer, case.get("expected_keywords", [])),
            "structured_field_score": structured_score,
            "response_seconds": round(time.perf_counter() - started, 2),
            "error": error,
        })
    output = ROOT / "evaluation/results.csv"
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved {len(results)} evaluation rows to {output}")


if __name__ == "__main__":
    main()
