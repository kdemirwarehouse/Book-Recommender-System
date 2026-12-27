"""On-disk format of a trained model: plain JSON and NumPy arrays, never pickles."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

CATALOG_FILE = "catalog.json"
NEIGHBORS_FILE = "neighbors.npz"
METADATA_FILE = "metadata.json"


@dataclass(frozen=True, slots=True)
class Book:
    isbn: str
    title: str
    author: str
    year: int | None
    publisher: str
    readers: int


@dataclass(frozen=True, slots=True)
class Artifact:
    """Books plus, for each book, its strongest neighbours (index and weight, best first)."""

    books: list[Book]
    neighbors: NDArray[np.int32]
    weights: NDArray[np.float32]
    metadata: dict[str, Any]

    def __post_init__(self) -> None:
        if self.neighbors.shape != self.weights.shape or len(self.neighbors) != len(self.books):
            raise ValueError("Artifact arrays do not match the catalog")

    def save(self, directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        catalog = json.dumps([asdict(book) for book in self.books], ensure_ascii=False)
        (directory / CATALOG_FILE).write_text(catalog, encoding="utf-8")
        np.savez_compressed(
            directory / NEIGHBORS_FILE, neighbors=self.neighbors, weights=self.weights
        )
        metadata = json.dumps(self.metadata, indent=2, ensure_ascii=False)
        (directory / METADATA_FILE).write_text(metadata + "\n", encoding="utf-8")

    @classmethod
    def load(cls, directory: Path) -> "Artifact":
        catalog = json.loads((directory / CATALOG_FILE).read_text(encoding="utf-8"))
        with np.load(directory / NEIGHBORS_FILE, allow_pickle=False) as arrays:
            neighbors, weights = arrays["neighbors"], arrays["weights"]
        metadata = json.loads((directory / METADATA_FILE).read_text(encoding="utf-8"))
        return cls([Book(**row) for row in catalog], neighbors, weights, metadata)
