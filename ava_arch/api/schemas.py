"""Validated API request and response models."""

from pydantic import BaseModel, Field, field_validator

MAX_TEXT_BYTES = 1_000_000


class AnalysisRequest(BaseModel):
    text: str = Field(max_length=1_000_000)

    @field_validator("text")
    @classmethod
    def limit_utf8_size(cls, text: str) -> str:
        if len(text.encode("utf-8")) > MAX_TEXT_BYTES:
            raise ValueError("text must not exceed 1 MB when encoded as UTF-8")
        return text


class EntropyRequest(AnalysisRequest):
    renyi_alpha: float = Field(default=2.0, gt=0, allow_inf_nan=False)
