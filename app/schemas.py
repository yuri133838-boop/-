from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl


class RequirementItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    keywords: list[str] = Field(..., min_length=1)


class ExtractRequest(BaseModel):
    url: HttpUrl
    requirements: list[RequirementItem] | None = None
    top_k: int = Field(default=3, ge=1, le=10)
    allow_insecure_ssl: bool = False


class MatchOut(BaseModel):
    snippet: str
    score: int


class RequirementOut(BaseModel):
    name: str
    matches: list[MatchOut]


class ExtractResponse(BaseModel):
    source_url: str
    fetched_at: str
    text_length: int
    results: list[RequirementOut]
