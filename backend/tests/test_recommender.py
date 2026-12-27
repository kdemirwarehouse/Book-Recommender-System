import dataclasses

import numpy as np
import pytest

from shelfmate.artifact import Artifact
from shelfmate.recommender import Recommender, UnknownBookError


def test_scores_add_up_and_name_the_strongest_source(artifact: Artifact) -> None:
    result = Recommender(artifact).recommend(["A", "E", "A"], 10)
    assert [r.book.isbn for r in result] == ["B", "C"]
    assert result[0].score == pytest.approx(1.3)
    assert result[0].because.isbn == "E"


def test_author_cap_ignores_case_and_accents(artifact: Artifact) -> None:
    result = Recommender(artifact).recommend(["E", "B"], 10)
    assert [r.book.isbn for r in result] == ["A", "C"]


def test_limit(artifact: Artifact) -> None:
    assert len(Recommender(artifact).recommend(["A"], 1)) == 1


def test_unknown_books_are_reported(artifact: Artifact) -> None:
    with pytest.raises(UnknownBookError, match="X, Y"):
        Recommender(artifact).recommend(["Y", "A", "X"], 5)


def test_search_matches_word_starts_in_any_order(artifact: Artifact) -> None:
    recommender = Recommender(artifact)
    assert [b.isbn for b in recommender.search("hill EMILE", 5)] == ["A"]
    assert [b.isbn for b in recommender.search("gard", 2)] == ["A", "B"]
    assert recommender.search("arden", 5) == []
    assert recommender.search("!!", 5) == []


def test_mismatched_arrays_are_rejected(artifact: Artifact) -> None:
    with pytest.raises(ValueError, match="do not match"):
        dataclasses.replace(artifact, weights=np.zeros((1, 1), dtype=np.float32))
