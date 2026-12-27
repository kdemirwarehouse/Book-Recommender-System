"""Load Book-Crossing files and turn them into a reader x book matrix."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from shelfmate.artifact import Book
from shelfmate.text import clean_display, clean_title, work_key

BOOKS_FILE = "BX-Books.csv"
RATINGS_FILE = "BX-Book-Ratings.csv"
FIRST_PLAUSIBLE_YEAR = 1450
LAST_PLAUSIBLE_YEAR = 2005  # The dataset was collected in 2004.


@dataclass(frozen=True, slots=True)
class DataConfig:
    min_book_readers: int = 20
    min_reader_books: int = 3
    max_reader_books: int = 2000
    min_liked_rating: int = 6
    min_average_rating: float = 5.0


@dataclass(frozen=True, slots=True)
class Dataset:
    books: list[Book]
    interactions: sparse.csr_matrix  # 1.0 where a reader read (and did not dislike) a book
    ratings: sparse.csr_matrix  # Raw 0-10 ratings on the same rows and columns


def load_raw(directory: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    books = pd.read_csv(
        directory / BOOKS_FILE, sep=";", encoding="latin-1", escapechar="\\", dtype=str
    )
    columns = ["isbn", "title", "author", "year", "publisher"]
    books = books.rename(
        columns={
            "ISBN": "isbn",
            "Book-Title": "title",
            "Book-Author": "author",
            "Year-Of-Publication": "year",
            "Publisher": "publisher",
        }
    )
    books = pd.DataFrame(books[columns]).fillna("")
    ratings = pd.read_csv(
        directory / RATINGS_FILE, sep=";", encoding="latin-1", dtype={"ISBN": str}
    ).rename(columns={"User-ID": "reader", "ISBN": "isbn", "Book-Rating": "rating"})
    return books, ratings


def build_dataset(books: pd.DataFrame, ratings: pd.DataFrame, config: DataConfig) -> Dataset:
    """Merge editions, drop dislikes and sparse rows, and index what is left.

    A rating of 0 means "read, not rated" in Book-Crossing, so it counts as a signal.
    """
    books = books.assign(
        work=[work_key(t, a) for t, a in zip(books["title"], books["author"], strict=True)]
    )
    merged = ratings.merge(books[["isbn", "work"]], on="isbn")
    merged = merged[~merged["work"].isin(_disliked_works(merged, config))]
    merged = merged[(merged["rating"] == 0) | (merged["rating"] >= config.min_liked_rating)]
    editions = merged.groupby(["work", "isbn"]).size().reset_index(name="n")
    pairs = merged.groupby(["reader", "work"])["rating"].max().reset_index()

    # Accounts with thousands of books are shops or bulk imports, not single readers.
    pairs = pairs[pairs.groupby("reader")["work"].transform("size") <= config.max_reader_books]
    pairs = _filter_sparse(pairs, config)
    if pairs.empty:
        raise ValueError("No interactions left after filtering")

    works = pairs["work"].value_counts().sort_index().sort_values(ascending=False, kind="stable")
    columns = pd.Index(works.index).get_indexer(pd.Index(pairs["work"]))
    rows, readers = pd.factorize(pairs["reader"], sort=True)
    shape = (len(readers), len(works))
    ones = np.ones(len(pairs), dtype=np.float32)
    values = pairs["rating"].to_numpy(dtype=np.float32)
    return Dataset(
        books=_describe(books, editions, works),
        interactions=sparse.csr_matrix((ones, (rows, columns)), shape=shape),
        ratings=sparse.csr_matrix((values, (rows, columns)), shape=shape),
    )


def _disliked_works(merged: pd.DataFrame, config: DataConfig) -> list[str]:
    """Books that readers rate badly on average.

    Mass giveaways such as "Wild Animus" have many unrated reads, which would
    otherwise look like popularity and leak into every recommendation.
    """
    rated = merged[merged["rating"] > 0].groupby("work")["rating"].agg(["mean", "size"])
    enough = rated["size"] >= config.min_book_readers
    return [str(work) for work in rated.index[enough & (rated["mean"] < config.min_average_rating)]]


def _filter_sparse(pairs: pd.DataFrame, config: DataConfig) -> pd.DataFrame:
    """Drop rare books and light readers until both limits hold."""
    while True:
        before = len(pairs)
        pairs = pairs[pairs.groupby("work")["reader"].transform("size") >= config.min_book_readers]
        pairs = pairs[pairs.groupby("reader")["work"].transform("size") >= config.min_reader_books]
        if len(pairs) == before:
            return pairs


def _describe(books: pd.DataFrame, editions: pd.DataFrame, works: "pd.Series[int]") -> list[Book]:
    """Represent every work by its most-read edition."""
    best = editions.sort_values(["n", "isbn"], ascending=[False, True]).drop_duplicates("work")
    chosen = best.set_index("work")["isbn"].reindex(works.index)
    details = books.drop_duplicates("isbn").set_index("isbn").loc[chosen.tolist()]
    columns = [details[name].astype(str).tolist() for name in details.columns.drop("work")]
    return [
        Book(
            isbn=isbn,
            title=clean_title(title),
            author=_author(author),
            year=_year(year),
            publisher=clean_display(publisher),
            readers=readers,
        )
        for isbn, title, author, year, publisher, readers in zip(
            details.index.astype(str).tolist(), *columns, works.tolist(), strict=True
        )
    ]


def _author(name: str) -> str:
    name = clean_display(name)
    return name.title() if name.isupper() or name.islower() else name


def _year(value: str) -> int | None:
    year = int(value) if value.isdigit() else 0
    return year if FIRST_PLAUSIBLE_YEAR <= year <= LAST_PLAUSIBLE_YEAR else None
