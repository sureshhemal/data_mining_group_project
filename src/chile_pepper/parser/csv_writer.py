"""Writing tables as CSV files."""

from pathlib import Path

import pandas as pd


class CsvWriter:
    """Writes each table as `<name>.csv` in one folder, creating the folder if needed.

    The files are UTF-8 with a byte order mark, so Excel shows headers such as
    `α-carotene` correctly; pandas reads them the same as plain UTF-8.
    """

    def __init__(self, folder: Path):
        self.folder = folder

    def path(self, name: str) -> Path:
        """Where the table called `name` is written."""
        return self.folder / f"{name}.csv"

    def write(self, name: str, table: pd.DataFrame) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.path(name)
        table.to_csv(path, index=False, encoding="utf-8-sig")
        return path
