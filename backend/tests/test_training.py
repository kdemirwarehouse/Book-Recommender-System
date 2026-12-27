from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import sparse

from shelfmate.artifact import Artifact
from shelfmate.training.cli import main
from shelfmate.training.data import DataConfig, build_dataset, load_raw
from shelfmate.training.evaluation import Fold, evaluate, split_readers
from shelfmate.training.models import ease, to_sparse, top_neighbors


def test_dataset_merges_editions_and_drops_dislikes(raw_data: Path) -> None:
    dataset = build_dataset(*load_raw(raw_data), DataConfig())
    titles = [book.title for book in dataset.books]
    assert len(titles) == len(set(titles)) == 20
    first = next(b for b in dataset.books if b.title == "Book0 & Co")
    assert (first.isbn, first.author, first.year) == ("I0", "Writer W0", 1999)
    disliked = next(i for i, b in enumerate(dataset.books) if b.isbn == "I15")
    assert dataset.interactions[0, disliked] == 0
    readers = [book.readers for book in dataset.books]
    assert readers == sorted(readers, reverse=True)
    assert np.asarray(dataset.interactions.sum(axis=0)).ravel().tolist() == readers


def test_badly_rated_books_are_dropped(raw_data: Path) -> None:
    books, ratings = load_raw(raw_data)
    giveaway = pd.DataFrame({"reader": range(120), "isbn": "I0", "rating": [2] * 60 + [0] * 60})
    ratings = pd.concat([ratings[~ratings["isbn"].isin(["I0", "I0B"])], giveaway])
    dataset = build_dataset(books, ratings, DataConfig())
    assert "I0" not in {book.isbn for book in dataset.books}


def test_empty_dataset_is_an_error(raw_data: Path) -> None:
    books, ratings = load_raw(raw_data)
    with pytest.raises(ValueError, match="No interactions"):
        build_dataset(books, pd.DataFrame(ratings.head(3)), DataConfig())


def test_ease_has_zero_diagonal_and_finds_co_read_books() -> None:
    matrix = sparse.csr_matrix(np.array([[1, 1, 0], [1, 1, 0], [0, 0, 1]], dtype=np.float32))
    weights = ease(matrix, l2=0.5)
    assert np.diag(weights).tolist() == [0, 0, 0]
    assert weights[0, 1] > weights[0, 2]


def test_top_neighbors_are_sorted_and_not_negative() -> None:
    weights = np.array([[0, 0.2, 0.9], [-1, 0, -2], [0.1, 0.3, 0]], dtype=np.float32)
    neighbors, values = top_neighbors(weights, 2)
    assert neighbors[0].tolist() == [2, 1]
    assert (values >= 0).all()
    assert to_sparse(neighbors, values)[0, 2] == pytest.approx(0.9)


def test_metrics_reward_perfect_ranking_and_ignore_shown_books() -> None:
    fold = Fold(
        shown=sparse.csr_matrix(np.array([[1, 0, 0, 0]], dtype=np.float32)),
        hidden=sparse.csr_matrix(np.array([[0, 1, 0, 0]], dtype=np.float32)),
    )
    perfect = evaluate(np.array([[9, 5, 1, 0]], dtype=np.float32), fold, k=1)
    wrong = evaluate(np.array([[9, 1, 5, 0]], dtype=np.float32), fold, k=1)
    assert (perfect.recall, perfect.ndcg) == (1.0, 1.0)
    assert (wrong.recall, wrong.ndcg) == (0.0, 0.0)


def test_split_keeps_readers_apart_and_hides_books_once() -> None:
    rng = np.random.default_rng(1)
    matrix = sparse.csr_matrix((rng.random((100, 30)) < 0.5).astype(np.float32))
    split = split_readers(matrix, seed=1)
    assert len(split.train_rows) == 70
    for fold in (split.validation, split.test):
        assert fold.shown.multiply(fold.hidden).nnz == 0


def test_training_command_learns_the_two_groups(raw_data: Path, tmp_path: Path) -> None:
    output = tmp_path / "artifacts"
    main(["--data", str(raw_data), "--output", str(output)])
    artifact = Artifact.load(output)
    groups = [int(b.isbn[1:].rstrip("B")) // 10 for b in artifact.books]
    for source, targets in enumerate(artifact.neighbors[:, :2]):
        assert {groups[t] for t in targets} == {groups[source]}
    metrics = artifact.metadata["metrics_at_10"]
    assert metrics[artifact.metadata["model"]]["ndcg"] > metrics["popularity"]["ndcg"]
