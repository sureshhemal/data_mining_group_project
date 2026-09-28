"""ExcelParser: every sheet copied into its own CSV file, cell for cell."""

import csv

import openpyxl
import pytest

from chile_pepper import config
from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.excel_parser import ExcelParser


def parse():
    return ExcelParser(CsvWriter(config.PROCESSED_DATA_DIR)).parse(config.RAW_DATA_FILE)


def sheet_as_text(sheet_name):
    """The sheet from its header row on, each cell as text, blank columns past the header left out."""
    sheet = openpyxl.load_workbook(config.RAW_DATA_FILE)[sheet_name]
    rows = list(sheet.iter_rows(min_row=2, values_only=True))
    width = rows[0].index(None) if None in rows[0] else len(rows[0])
    return [[str(value) for value in row[:width]] for row in rows]


def csv_as_text(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def test_writes_one_csv_per_sheet():
    assert parse() == [
        config.PROCESSED_DATA_DIR / Dataset.PHENOTYPES.value,
        config.PROCESSED_DATA_DIR / Dataset.GENOTYPES.value,
    ]


@pytest.mark.parametrize("sheet, dataset", [("S1", Dataset.PHENOTYPES), ("S2", Dataset.GENOTYPES)])
def test_every_cell_matches_the_workbook(sheet, dataset):
    parse()

    assert csv_as_text(config.PROCESSED_DATA_DIR / dataset.value) == sheet_as_text(sheet)


def test_missing_workbook_raises_an_error_naming_it(tmp_path):
    missing = tmp_path / "missing.xlsx"

    with pytest.raises(FileNotFoundError, match="The workbook is missing") as error:
        ExcelParser(CsvWriter(tmp_path)).parse(missing)

    assert str(missing) in str(error.value)


def test_outputs_are_the_files_parse_writes():
    parser = ExcelParser(CsvWriter(config.PROCESSED_DATA_DIR))

    assert parser.outputs() == parser.parse(config.RAW_DATA_FILE)
