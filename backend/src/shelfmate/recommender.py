"""Search and recommendation logic over a trained artifact."""

from collections import Counter, defaultdict
from collections.abc import Collection, Sequence
from dataclasses import dataclass

from shelfmate.artifact import Artifact, Book
from shelfmate.text import normalize

MAX_PER_AUTHOR = 2


class UnknownBookError(LookupError):
    """Raised when an ISBN is not in the catalog."""

    def __init__(self, isbns: Collection[str]) -> None:
        self.isbns = sorted(isbns)
        super().__init__(f"Unknown ISBN: {', '.join(self.isbns)}")


@dataclass(frozen=True, slots=True)
class Recommendation:
    book: Book
    score: float
    because: Book  # The chosen book that contributed most


class Recommender:
    def __init__(self, artifact: Artifact) -> None:
        self._artifact = artifact
        self._index = {book.isbn: i for i, book in enumerate(artifact.books)}
        # A leading space before every word turns "word starts with" into a substring test.
        self._search = [f" {normalize(f'{b.title} {b.author}')}" for b in artifact.books]

    @property
    def size(self) -> int:
        return len(self._artifact.books)

    def get(self, isbn: str) -> Book:
        return self._artifact.books[self._lookup([isbn])[0]]

    def popular(self, limit: int) -> list[Book]:
        """Books are stored from most to least read."""
        return self._artifact.books[:limit]

    def search(self, query: str, limit: int) -> list[Book]:
        """Books where every query word starts a word of the title or author."""
        words = [f" {word}" for word in normalize(query).split()]
        if not words:
            return []
        matches: list[Book] = []
        for book, text in zip(self._artifact.books, self._search, strict=True):
            if all(word in text for word in words):
                matches.append(book)
                if len(matches) == limit:
                    break
        return matches

    def recommend(self, isbns: Sequence[str], limit: int) -> list[Recommendation]:
        """Add up neighbour weights of the chosen books, with a cap per author."""
        chosen = self._lookup(dict.fromkeys(isbns))
        scores: defaultdict[int, float] = defaultdict(float)
        strongest: dict[int, tuple[float, int]] = {}
        for source in chosen:
            pairs = zip(
                self._artifact.neighbors[source].tolist(),
                self._artifact.weights[source].tolist(),
                strict=True,
            )
            for target, weight in pairs:
                if weight <= 0 or target in chosen:
                    continue
                scores[target] += weight
                if weight > strongest.get(target, (0.0, -1))[0]:
                    strongest[target] = (weight, source)

        books = self._artifact.books
        per_author: Counter[str] = Counter()
        result: list[Recommendation] = []
        for target in sorted(scores, key=lambda i: (-scores[i], i)):
            author = normalize(books[target].author)
            if per_author[author] >= MAX_PER_AUTHOR:
                continue
            per_author[author] += 1
            because = books[strongest[target][1]]
            result.append(Recommendation(books[target], scores[target], because))
            if len(result) == limit:
                break
        return result

    def _lookup(self, isbns: Collection[str]) -> list[int]:
        unknown = [isbn for isbn in isbns if isbn not in self._index]
        if unknown:
            raise UnknownBookError(unknown)
        return [self._index[isbn] for isbn in isbns]
