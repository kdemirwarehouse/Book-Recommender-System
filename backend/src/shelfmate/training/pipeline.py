"""Choose a model on validation readers, report on test readers, then train on everyone."""

import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from functools import partial
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy import sparse

from shelfmate.artifact import Artifact
from shelfmate.training.data import DataConfig, Dataset
from shelfmate.training.evaluation import Fold, evaluate, split_readers
from shelfmate.training.models import Weights, cosine, ease, euclidean, to_sparse, top_neighbors

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class TrainConfig:
    data: DataConfig = field(default_factory=DataConfig)
    neighbors: int = 30
    l2_grid: tuple[float, ...] = (12.0, 25.0, 50.0, 100.0, 200.0, 400.0)
    seed: int = 42


def _score(weights: Weights, fold: Fold, neighbors: int) -> NDArray[np.float32]:
    """Score with truncated neighbour lists, exactly what the API serves."""
    pruned: sparse.csr_matrix = to_sparse(*top_neighbors(weights, neighbors))
    return np.asarray((fold.shown @ pruned).toarray(), dtype=np.float32)


def train(dataset: Dataset, config: TrainConfig) -> Artifact:
    split = split_readers(dataset.interactions, config.seed)
    known = dataset.interactions[split.train_rows]

    candidates: dict[str, Callable[[sparse.csr_matrix], Weights]] = {"cosine": cosine}
    candidates |= {f"ease_l2_{l2:g}": partial(ease, l2=l2) for l2 in config.l2_grid}
    validation: dict[str, float] = {}
    for name, fit in candidates.items():
        scores = _score(fit(known), split.validation, config.neighbors)
        validation[name] = evaluate(scores, split.validation).ndcg
        logger.info("validation %s ndcg@10=%.4f", name, validation[name])
    best = max(validation, key=lambda name: validation[name])

    popularity = np.asarray(known.sum(axis=0), dtype=np.float32).ravel()
    test = split.test
    legacy = euclidean(dataset.ratings[split.train_rows])
    results = {
        best: evaluate(_score(candidates[best](known), test, config.neighbors), test),
        "popularity": evaluate(np.tile(popularity, (test.shown.shape[0], 1)), test),
        "legacy_euclidean_knn": evaluate(_score(legacy, test, 5), test),
    }
    for name, metrics in results.items():
        logger.info("test %s recall@10=%.4f ndcg@10=%.4f", name, metrics.recall, metrics.ndcg)

    neighbors, weights = top_neighbors(candidates[best](dataset.interactions), config.neighbors)
    metadata: dict[str, Any] = {
        "model": best,
        "neighbors": neighbors.shape[1],
        "seed": config.seed,
        "books": len(dataset.books),
        "readers": dataset.interactions.shape[0],
        "interactions": dataset.interactions.nnz,
        "test_readers": test.shown.shape[0],
        "validation_ndcg_at_10": {name: round(value, 4) for name, value in validation.items()},
        "metrics_at_10": {
            name: {key: round(value, 4) for key, value in asdict(metrics).items()}
            for name, metrics in results.items()
        },
    }
    return Artifact(dataset.books, neighbors, weights, metadata)
