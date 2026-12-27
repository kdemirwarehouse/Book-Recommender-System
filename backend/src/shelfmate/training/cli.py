"""Command line entry point: ``shelfmate-train``."""

import argparse
import logging
from collections.abc import Sequence
from pathlib import Path

from shelfmate.training.data import build_dataset, load_raw
from shelfmate.training.pipeline import TrainConfig, train


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate the recommender")
    parser.add_argument("--data", type=Path, default=Path("../data/raw"))
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    config = TrainConfig()
    dataset = build_dataset(*load_raw(args.data), config.data)
    artifact = train(dataset, config)
    artifact.save(args.output)
    logging.getLogger(__name__).info("saved %d books to %s", len(artifact.books), args.output)
