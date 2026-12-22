"""Schemas for FraudTraceBench annotations (rubrics.json)."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RubricSpan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    span_id: str = Field(pattern=r"^s[1-9][0-9]*$")
    granularity: Literal["paragraph", "figure", "table", "data_point"]
    location: str = Field(min_length=1)
    evidence_type: Literal["fabrication", "falsification", "plagiarism", "other"]
    rubric: str = Field(min_length=1)
    source_quote: str = Field(min_length=1)


class Rubrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    paper_id: str = Field(pattern=r"^FT[BC]-[0-9a-f]{4}$")
    source: str = Field(min_length=1)
    verdict: Literal["confirmed", "suspected"]
    spans: list[RubricSpan] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_span_ids(self) -> "Rubrics":
        ids = [s.span_id for s in self.spans]
        if len(ids) != len(set(ids)):
            raise ValueError("span_id values must be unique within a paper")
        return self