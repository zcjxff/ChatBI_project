from __future__ import annotations

from typing import Literal, TypeAlias

from pydantic import BaseModel, Field, field_validator


JSONScalar: TypeAlias = str | int | float | bool | None


class ChatQueryRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=500,
        description="需要分析的自然语言问题",
        examples=["每天的购买用户率是多少？"],
    )

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("问题不能为空")
        return normalized


class ChatChart(BaseModel):
    type: Literal["line", "bar", "pie"]
    title: str = Field(min_length=1, max_length=100)
    x_field: str = Field(min_length=1)
    y_field: str = Field(min_length=1)
    series_field: str | None = None


class ChatQuerySuccess(BaseModel):
    status: Literal["success"] = "success"
    question: str
    explanation: str
    answer: str
    chart: ChatChart | None
    sql: str
    tables: list[str]
    columns: list[str]
    rows: list[list[JSONScalar]]
    row_count: int
    row_limit: int
    query_elapsed_ms: float
    provider: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    interpretation_prompt_tokens: int | None
    interpretation_completion_tokens: int | None


class ChatQueryUnsupported(BaseModel):
    status: Literal["unsupported"] = "unsupported"
    question: str
    explanation: str
    provider: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None


class ChatQueryFailure(BaseModel):
    status: Literal["error"] = "error"
    question: str
    error_type: str
    message: str
    mysql_errno: int | None = None
    elapsed_ms: float | None = None
    provider: str | None = None
    model: str | None = None


ChatQueryOutcome: TypeAlias = (
    ChatQuerySuccess | ChatQueryUnsupported | ChatQueryFailure
)
