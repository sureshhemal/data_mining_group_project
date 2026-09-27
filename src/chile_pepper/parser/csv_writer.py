"""Writing tables as CSV files."""

from pathlib import Path

import pandas as pd

from chile_pepper.datasets.dataset import Dataset


class CsvWriter:
    """Writes each table under its dataset's file name in one folder, creating the folder if needed.

    The files are UTF-8 with a byte order mark, so Excel shows headers such as
    `α-carotene` correctly; pandas reads them the same as plain UTF-8.
    """

    def __init__(self, folder: Path):
        self.folder = folder

    def path(self, dataset: Dataset) -> Path:
        """Where the dataset is written."""
        return self.folder / dataset.value

    def write(self, dataset: Dataset, table: pd.DataFrame) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.path(dataset)
        table.to_csv(path, index=False, encoding="utf-8-sig")
        return path
