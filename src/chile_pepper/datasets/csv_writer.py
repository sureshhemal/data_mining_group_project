"""Writing tables as CSV files."""

from pathlib import Path

import pandas as pd

from chile_pepper import config


class CsvWriter:
    """Writes tables as CSV files in PROCESSED_DATA_DIR, creating the folder if needed.

    It knows nothing about which files the pipeline uses: callers give each file its name,
    and `.csv` is added when the name does not end in it. The files are UTF-8 with a byte order mark, so Excel shows
    headers such as `α-carotene` correctly; pandas reads them the same as plain UTF-8.
    """

    def __init__(self):
        self.folder = config.PROCESSED_DATA_DIR

    def path(self, file_name: str) -> Path:
        """Where a file of this name is written, with `.csv` added when it is missing."""
        full_name = file_name if file_name.endswith('.csv') else f'{file_name}.csv'
        return self.folder / full_name

    def write(self, file_name: str, table: pd.DataFrame, keep_index: bool = False) -> Path:
        """Writes the table and returns its path. The index is left out unless `keep_index`."""
        path = self.path(file_name)
        self.folder.mkdir(parents=True, exist_ok=True)
        table.to_csv(path, index=keep_index, encoding='utf-8-sig')
        return path
