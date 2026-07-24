"""Small output parsers for local FLAN-T5 field generations."""

from __future__ import annotations

import re

from langchain_core.output_parsers import BaseOutputParser

from output_parsers.memorymate_response import ResponsePriority

PLACEHOLDERS = {
    "answer", "medicine", "medicine information", "next task", "summary",
    "priority", "recommendation", "recommendations", "one short recommendation",
}


def clean_model_text(text: str) -> str:
    cleaned = text.replace("```json", "").replace("```", "").strip()
    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    if not lines:
        return ""
    cleaned = lines[0]
    cleaned = re.sub(
        r"^(answer|response|medicine|next task|summary|priority)\s*:\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.strip(" \t\r\n\"'")


class CleanTextOutputParser(BaseOutputParser[str]):
    fallback: str
    max_length: int = 600

    def parse(self, text: str) -> str:
        cleaned = clean_model_text(text)
        if not cleaned or cleaned.lower() in PLACEHOLDERS:
            return self.fallback
        return cleaned[: self.max_length].rstrip()

    @property
    def _type(self) -> str:
        return "memorymate_clean_text"


class PriorityOutputParser(BaseOutputParser[ResponsePriority]):
    default_priority: ResponsePriority = ResponsePriority.LOW

    def parse(self, text: str) -> ResponsePriority:
        cleaned = clean_model_text(text).lower()
        for priority in (
            ResponsePriority.URGENT,
            ResponsePriority.HIGH,
            ResponsePriority.MEDIUM,
            ResponsePriority.LOW,
        ):
            if re.search(rf"\b{priority.value}\b", cleaned):
                return priority
        return self.default_priority

    @property
    def _type(self) -> str:
        return "memorymate_priority"


class RecommendationListOutputParser(BaseOutputParser[list[str]]):
    fallback: tuple[str, ...] = (
        "Follow the current care plan and ask a caregiver if you are unsure.",
    )
    max_items: int = 3
    max_item_length: int = 220

    def parse(self, text: str) -> list[str]:
        cleaned = text.replace("```json", "").replace("```", "").strip()
        parts = re.split(r"\r?\n|\||;", cleaned)
        result: list[str] = []
        for part in parts:
            item = re.sub(r"^\s*(?:[-*•]+|\d+[.)])\s*", "", part)
            item = re.sub(r"^recommendations?\s*:\s*", "", item, flags=re.IGNORECASE)
            item = item.strip(" \t\r\n\"'")
            if not item or item.lower() in PLACEHOLDERS:
                continue
            item = item[: self.max_item_length].rstrip()
            if item not in result:
                result.append(item)
            if len(result) >= self.max_items:
                break
        return result or list(self.fallback)

    @property
    def _type(self) -> str:
        return "memorymate_recommendation_list"
