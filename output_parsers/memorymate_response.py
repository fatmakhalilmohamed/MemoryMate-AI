"""Pydantic schema and LangChain parser for structured AI responses."""

from __future__ import annotations

from enum import Enum

from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ResponsePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class MemoryMateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    medicine: str = Field(min_length=1, max_length=300)
    next_task: str = Field(min_length=1, max_length=300)
    summary: str = Field(min_length=1, max_length=600)
    priority: ResponsePriority
    recommendations: list[str] = Field(min_length=1, max_length=5)

    @field_validator("medicine", "next_task", "summary", mode="before")
    @classmethod
    def clean_text(cls, value: object) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("A non-empty string is required.")
        return value.strip()

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_priority(cls, value: object) -> object:
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("recommendations", mode="before")
    @classmethod
    def clean_recommendations(cls, value: object) -> list[str]:
        if not isinstance(value, list):
            raise TypeError("Recommendations must be a list.")
        result: list[str] = []
        for item in value:
            if isinstance(item, str) and item.strip() and item.strip() not in result:
                result.append(item.strip())
        if not result:
            raise ValueError("At least one recommendation is required.")
        return result[:5]


def create_memorymate_output_parser() -> PydanticOutputParser:
    return PydanticOutputParser(pydantic_object=MemoryMateResponse)


def get_memorymate_format_instructions() -> str:
    return create_memorymate_output_parser().get_format_instructions()
