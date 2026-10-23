from dataclasses import dataclass

import pandas as pd
from pandas import DataFrame

from chile_pepper import config
from chile_pepper.datasets.dataset import Dataset


@dataclass(frozen=True)
class Datasets:
    phenotypes: DataFrame
    genotypes: DataFrame

    def __getitem__(self, dataset: Dataset) -> DataFrame:
        return getattr(self, dataset.name.lower())


class DatasetLoader:
    def __init__(self):
        self.folder = config.PROCESSED_DATA_DIR

    def load(self, dataset: Dataset) -> DataFrame:
        path = self.folder / dataset.value
        if not path.is_file():
            raise FileNotFoundError(f'{dataset} not found in {self.folder}; run `uv run chile-pepper convert`')

        return pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')

    def load_all(self) -> Datasets:
        return Datasets(
            phenotypes=self.load(Dataset.PHENOTYPES),
            genotypes=self.load(Dataset.GENOTYPES),
        )
