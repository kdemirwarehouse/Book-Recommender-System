"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from shelfmate.api.schemas import (
    BookOut,
    Health,
    ModelInfo,
    RecommendationIn,
    RecommendationOut,
)
from shelfmate.api.settings import Settings
from shelfmate.artifact import Artifact
from shelfmate.recommender import Recommender, UnknownBookError

router = APIRouter(prefix="/api/v1")


def get_recommender(request: Request) -> Recommender:
    recommender: Recommender = request.app.state.recommender
    return recommender


RecommenderDep = Annotated[Recommender, Depends(get_recommender)]
Limit = Annotated[int, Query(ge=1, le=50)]


@router.get("/books", tags=["books"])
def search_books(
    recommender: RecommenderDep,
    q: Annotated[str, Query(min_length=1, max_length=100)],
    limit: Limit = 10,
) -> list[BookOut]:
    """Search by title or author, most-read books first."""
    return [BookOut.model_validate(book) for book in recommender.search(q, limit)]


@router.get("/books/popular", tags=["books"])
def popular_books(recommender: RecommenderDep, limit: Limit = 12) -> list[BookOut]:
    return [BookOut.model_validate(book) for book in recommender.popular(limit)]


@router.get("/books/{isbn}", tags=["books"])
def get_book(recommender: RecommenderDep, isbn: str) -> BookOut:
    return BookOut.model_validate(recommender.get(isbn))


@router.post("/recommendations", tags=["recommendations"])
def recommend(recommender: RecommenderDep, body: RecommendationIn) -> list[RecommendationOut]:
    """Recommend books for a shelf of chosen books."""
    found = recommender.recommend(body.isbns, body.limit)
    return [RecommendationOut.model_validate(item, from_attributes=True) for item in found]


@router.get("/model", tags=["model"])
def model_info(request: Request) -> ModelInfo:
    """Training settings and offline test metrics of the served model."""
    return ModelInfo(metadata=request.app.state.metadata)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        artifact = Artifact.load(settings.artifact_dir)
        app.state.recommender = Recommender(artifact)
        app.state.metadata = artifact.metadata
        yield

    app = FastAPI(title="Shelfmate API", version="1.0.0", lifespan=lifespan)
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    @app.exception_handler(UnknownBookError)
    async def unknown_book(_: Request, error: UnknownBookError) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status.HTTP_404_NOT_FOUND)

    @app.get("/health", tags=["health"])
    def health(recommender: RecommenderDep) -> Health:
        return Health(status="ok", books=recommender.size)

    app.include_router(router)
    return app
