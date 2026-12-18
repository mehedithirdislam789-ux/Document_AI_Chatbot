from typing import Literal
from pydantic import BaseModel, Field


class Question(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    document_ids: list[str] | None = None

    conversation_id: str | None = None

    language: Literal["en", "de"] = "en"