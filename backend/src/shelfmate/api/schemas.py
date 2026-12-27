"""Request and response bodies."""

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field

Isbn = Annotated[str, Field(min_length=1, max_length=20, examples=["0316666343"])]


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    isbn: str
    title: str
    author: str
    year: int | None
    publisher: str
    readers: int = Field(description="Readers of this book in the dataset")


class RecommendationIn(BaseModel):
    isbns: list[Isbn] = Field(min_length=1, max_length=50)
    limit: int = Field(default=12, ge=1, le=50)


class RecommendationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    book: BookOut
    score: float
    because: BookOut = Field(description="The chosen book that contributed most")


class Health(BaseModel):
    status: str
    books: int


class ModelInfo(BaseModel):
    metadata: dict[str, Any]
