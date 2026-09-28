"""CsvWriter: a CSV file per file name, in a folder it creates."""

import pandas as pd

from chile_pepper import config
from chile_pepper.datasets.csv_writer import CsvWriter


def test_writes_the_table_under_its_file_name_in_a_new_folder():
    table = pd.DataFrame({"GBS ids": ["GBS001"], "α-carotene": [0.75]}, dtype=object)

    path = CsvWriter(config.PROCESSED_DATA_DIR).write("phenotypes.csv", table)

    assert path == config.PROCESSED_DATA_DIR / "phenotypes.csv"
    assert path.read_text(encoding="utf-8-sig").splitlines() == ["GBS ids,α-carotene", "GBS001,0.75"]


def test_starts_with_a_byte_order_mark_for_excel():
    path = CsvWriter(config.PROCESSED_DATA_DIR).write("phenotypes.csv", pd.DataFrame({"a": [1]}))

    assert path.read_bytes().startswith(b"\xef\xbb\xbf")


def test_pandas_reads_the_headers_without_the_mark():
    table = pd.DataFrame({"GBS ids": ["GBS001"]})
    path = CsvWriter(config.PROCESSED_DATA_DIR).write("phenotypes.csv", table)

    assert list(pd.read_csv(path).columns) == ["GBS ids"]


def test_path_is_the_folder_and_the_file_name():
    assert CsvWriter(config.PROCESSED_DATA_DIR).path("x.csv") == config.PROCESSED_DATA_DIR / "x.csv"


def test_csv_is_added_when_the_name_has_no_extension():
    path = CsvWriter(config.PROCESSED_DATA_DIR).write("results", pd.DataFrame({"a": [1]}))

    assert path == config.PROCESSED_DATA_DIR / "results.csv"
    assert path.is_file()


def test_a_name_ending_in_csv_is_kept_as_it_is():
    assert CsvWriter(config.PROCESSED_DATA_DIR).path("results.csv") == config.PROCESSED_DATA_DIR / "results.csv"


def test_the_index_is_left_out_by_default():
    table = pd.DataFrame({"distance": [0.1]}, index=pd.Index(["GBS001"], name="variety"))

    path = CsvWriter(config.PROCESSED_DATA_DIR).write("distances.csv", table)

    assert path.read_text(encoding="utf-8-sig").splitlines() == ["distance", "0.1"]


def test_keep_index_keeps_the_row_labels():
    table = pd.DataFrame({"distance": [0.1]}, index=pd.Index(["GBS001"], name="variety"))

    path = CsvWriter(config.PROCESSED_DATA_DIR).write("distances.csv", table, keep_index=True)

    assert path.read_text(encoding="utf-8-sig").splitlines() == ["variety,distance", "GBS001,0.1"]

