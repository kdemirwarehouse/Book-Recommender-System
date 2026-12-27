import csv
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from shelfmate.api.app import create_app
from shelfmate.api.settings import Settings
from shelfmate.artifact import Artifact, Book


def book(isbn: str, title: str, author: str, readers: int = 10) -> Book:
    return Book(isbn, title, author, 2000, "Press", readers)


@pytest.fixture
def artifact() -> Artifact:
    books = [
        book("A", "Émile's Garden", "Zoë Hill", 50),
        book("B", "Garden Two", "Zoë Hill", 40),
        book("C", "Garden Three", "ZOE HILL", 30),
        book("D", "Garden Four", "Zoë Hill", 20),
        book("E", "The Sea", "Ann Lee", 10),
    ]
    neighbors = np.array([[1, 2], [2, 3], [3, 4], [4, 0], [0, 1]], dtype=np.int32)
    weights = np.array([[0.5, 0.4], [0.3, 0.2], [0.6, 0.1], [0.2, 0.0], [0.9, 0.8]], np.float32)
    return Artifact(books, neighbors, weights, {"model": "test"})


@pytest.fixture
def client(artifact: Artifact, tmp_path: Path) -> Iterator[TestClient]:
    artifact.save(tmp_path)
    settings = Settings(artifact_dir=tmp_path, cors_origins=["https://example.com"])
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture
def raw_data(tmp_path: Path) -> Path:
    """Two taste groups of 60 readers; each group reads its own ten books."""
    directory = tmp_path / "raw"
    directory.mkdir()
    rng = np.random.default_rng(0)
    options = {"delimiter": ";", "quoting": csv.QUOTE_ALL}
    with (directory / "BX-Books.csv").open("w", encoding="latin-1", newline="") as file:
        writer = csv.writer(file, **options)  # type: ignore[arg-type]
        writer.writerow(
            ["ISBN", "Book-Title", "Book-Author", "Year-Of-Publication", "Publisher", "Image"]
        )
        for i in range(20):
            writer.writerow([f"I{i}", f"Book{i} &amp; Co", f"WRITER W{i}", "1999", "P", "x"])
        writer.writerow(["I0B", "Book0 &amp; Co (Paperback)", "Writer W0", "0", "P", "x"])
    with (directory / "BX-Book-Ratings.csv").open("w", encoding="latin-1", newline="") as file:
        writer = csv.writer(file, **options)  # type: ignore[arg-type]
        writer.writerow(["User-ID", "ISBN", "Book-Rating"])
        for reader in range(120):
            group = reader % 2
            for i in rng.choice(10, size=7, replace=False):
                writer.writerow([reader, f"I{group * 10 + i}", 8])
        writer.writerow([0, "I0B", 9])
        writer.writerow([0, "I15", 1])
    return directory
