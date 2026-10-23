from pathlib import Path

import pandas as pd
from pandas import DataFrame

from chile_pepper.datasets.dataset import Dataset


class SheetReader:
    sheet: str
    dataset: Dataset
    header_row = 2  # as Excel numbers rows

    def read(self, workbook: Path) -> DataFrame:
        return pd.read_excel(
            io=workbook,
            sheet_name=self.sheet,
            header=self.header_row - 1,
            # an exact copy: `NA` and `NN` stay text, and a name stored as a number stays a number
            dtype=object,
            keep_default_na=False,
            na_values=[],
        )
