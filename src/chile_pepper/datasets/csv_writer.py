from pathlib import Path

import pandas as pd

from chile_pepper import config


class CsvWriter:
    def __init__(self):
        self.folder = config.PROCESSED_DATA_DIR

    def path(self, file_name: str) -> Path:
        full_name = file_name if file_name.endswith('.csv') else f'{file_name}.csv'
        return self.folder / full_name

    def write(self, file_name: str, table: pd.DataFrame, keep_index: bool = False) -> Path:
        path = self.path(file_name)
        self.folder.mkdir(parents=True, exist_ok=True)
        # the byte order mark makes Excel show headers such as α-carotene correctly
        table.to_csv(path, index=keep_index, encoding='utf-8-sig')
        return path
