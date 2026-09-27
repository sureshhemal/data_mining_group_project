"""Reading the sheets of the NMSU workbook, exactly as they are stored."""

from pathlib import Path
from typing import Any

import pandas as pd
from pandas import DataFrame

from chile_pepper.datasets.dataset import Dataset


class SheetReader:
    """Reads one sheet as an exact copy: every header and value as Excel stores it.

    Nothing is renamed, dropped, converted or treated as missing: `NA` and `NN` stay text,
    and a name stored as a number stays a number. Only the title line above the header and
    blank columns past the last header are left out, as they are layout rather than data.
    """

    sheet: str  # the sheet's name in the workbook
    dataset: Dataset  # the file the sheet is copied into
    header_row = 2  # the row holding the headers, as Excel numbers rows

    def read(self, workbook: Path) -> DataFrame:
        return pd.read_excel(
            io=workbook,
            sheet_name=self.sheet,
            header=self.header_row - 1,
            dtype=object,
            keep_default_na=False,
            na_values=[],
        )
