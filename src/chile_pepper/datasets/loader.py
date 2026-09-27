"""Loading the files passed between the stages of the pipeline."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from pandas import DataFrame

from chile_pepper.datasets.dataset import Dataset


@dataclass(frozen=True)
class Datasets:
    """Every dataset, loaded: one attribute per member of Dataset, named after it in lower case."""

    phenotypes: DataFrame
    genotypes: DataFrame

    def __getitem__(self, dataset: Dataset) -> DataFrame:
        """The table for a dataset, for code that goes through every Dataset in turn."""
        return getattr(self, dataset.name.lower())


class DatasetLoader:
    """Loads each dataset from one folder, every value as the text written in the file.

    Nothing is converted or treated as missing: `NA` and `NN` stay text, and so do numbers
    such as `10548` or `263.21`. Turning them into numbers is the job of whoever uses them.
    """

    def __init__(self, folder: Path):
        self.folder = folder

    def load(self, dataset: Dataset) -> DataFrame:
        path = self.folder / dataset.value
        if not path.is_file():
            raise FileNotFoundError(
                f"{dataset} not found in {self.folder}; run `uv run chile-pepper convert`"
            )

        return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")

    def load_all(self) -> Datasets:
        return Datasets(
            phenotypes=self.load(Dataset.PHENOTYPES),
            genotypes=self.load(Dataset.GENOTYPES),
        )
