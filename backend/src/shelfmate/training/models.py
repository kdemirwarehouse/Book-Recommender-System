"""Item-to-item models. Each one returns a dense book x book weight matrix."""

import numpy as np
from numpy.typing import NDArray
from scipy import sparse

Weights = NDArray[np.float32]


def _gram(matrix: sparse.csr_matrix) -> Weights:
    return np.asarray((matrix.T @ matrix).toarray(), dtype=np.float32)


def ease(interactions: sparse.csr_matrix, l2: float) -> Weights:
    """EASE (Steck, 2019): closed-form linear autoencoder with a zero diagonal."""
    gram = _gram(interactions)
    gram[np.diag_indices_from(gram)] += l2
    precision = np.linalg.inv(gram)
    weights = -precision / np.diag(precision)
    np.fill_diagonal(weights, 0.0)
    return np.asarray(weights, dtype=np.float32)


def cosine(interactions: sparse.csr_matrix) -> Weights:
    gram = _gram(interactions)
    norms = np.sqrt(np.maximum(np.diag(gram), 1.0))
    weights = gram / np.outer(norms, norms)
    np.fill_diagonal(weights, 0.0)
    return np.asarray(weights, dtype=np.float32)


def euclidean(ratings: sparse.csr_matrix) -> Weights:
    """The project's first model: Euclidean KNN on zero-filled ratings. Kept as a baseline."""
    gram = _gram(ratings)
    squares = np.diag(gram)
    distances = np.sqrt(np.maximum(squares[:, None] + squares - 2 * gram, 0.0))
    weights = 1.0 / (1.0 + distances)
    np.fill_diagonal(weights, 0.0)
    return np.asarray(weights, dtype=np.float32)


def top_neighbors(weights: Weights, k: int) -> tuple[NDArray[np.int32], Weights]:
    """Strongest ``k`` neighbours per book, best first. Negative weights become 0."""
    k = min(k, weights.shape[1])
    candidates = np.argpartition(-weights, k - 1, axis=1)[:, :k]
    values = np.take_along_axis(weights, candidates, axis=1)
    order = np.argsort(-values, axis=1, kind="stable")
    neighbors = np.take_along_axis(candidates, order, axis=1).astype(np.int32)
    best = np.maximum(np.take_along_axis(values, order, axis=1), 0.0).astype(np.float32)
    return neighbors, best


def to_sparse(neighbors: NDArray[np.int32], weights: Weights) -> sparse.csr_matrix:
    """Rebuild a sparse weight matrix from neighbour lists."""
    size, k = neighbors.shape
    rows = np.repeat(np.arange(size), k)
    return sparse.csr_matrix((weights.ravel(), (rows, neighbors.ravel())), shape=(size, size))
