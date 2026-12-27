"""Offline evaluation on readers the model never saw during training."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy import sparse

EVALUATION_SHARE = 0.15
HOLDOUT_SHARE = 0.2
MIN_READER_BOOKS = 5


@dataclass(frozen=True, slots=True)
class Fold:
    """Books shown to the model and books hidden from it, for the same readers."""

    shown: sparse.csr_matrix
    hidden: sparse.csr_matrix


@dataclass(frozen=True, slots=True)
class Split:
    train_rows: NDArray[np.intp]
    validation: Fold
    test: Fold


@dataclass(frozen=True, slots=True)
class Metrics:
    recall: float
    ndcg: float
    coverage: float


def split_readers(interactions: sparse.csr_matrix, seed: int) -> Split:
    """70% of readers train the models, 15% choose one and 15% give the final score."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(interactions.shape[0])
    size = max(int(len(order) * EVALUATION_SHARE), 1)
    return Split(
        train_rows=np.sort(order[2 * size :]),
        validation=_hide_books(interactions[order[:size]], rng),
        test=_hide_books(interactions[order[size : 2 * size]], rng),
    )


def _hide_books(matrix: sparse.csr_matrix, rng: np.random.Generator) -> Fold:
    matrix = matrix[np.diff(matrix.indptr) >= MIN_READER_BOOKS]
    entries = matrix.tocoo()
    hide = rng.random(entries.nnz) < HOLDOUT_SHARE

    def pick(mask: NDArray[np.bool_]) -> sparse.csr_matrix:
        values = (entries.data[mask], (entries.row[mask], entries.col[mask]))
        return sparse.csr_matrix(values, shape=matrix.shape)

    shown, hidden = pick(~hide), pick(hide)
    usable = (np.diff(shown.indptr) > 0) & (np.diff(hidden.indptr) > 0)
    return Fold(shown[usable], hidden[usable])


def evaluate(scores: NDArray[np.float32], fold: Fold, k: int = 10) -> Metrics:
    """Recall@k (capped at the number of hidden books), NDCG@k and catalog coverage."""
    ranked = scores.copy()
    ranked[fold.shown.nonzero()] = -np.inf
    top = np.argsort(-ranked, axis=1, kind="stable")[:, :k]
    relevant = fold.hidden.toarray() > 0
    hits = np.take_along_axis(relevant, top, axis=1)
    possible = np.minimum(relevant.sum(axis=1), k)
    discounts = 1.0 / np.log2(np.arange(2, k + 2))
    ideal = np.cumsum(discounts)[possible - 1]
    return Metrics(
        recall=float((hits.sum(axis=1) / possible).mean()),
        ndcg=float(((hits * discounts[: hits.shape[1]]).sum(axis=1) / ideal).mean()),
        coverage=float(len(np.unique(top)) / scores.shape[1]),
    )
