"""CsvWriter: one CSV file per dataset, in a folder it creates."""

import pandas as pd

from chile_pepper import config
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.csv_writer import CsvWriter


def test_writes_the_table_under_its_dataset_name_in_a_new_folder():
    table = pd.DataFrame({"GBS ids": ["GBS001"], "α-carotene": [0.75]}, dtype=object)

    path = CsvWriter(config.PROCESSED_DATA_DIR).write(Dataset.PHENOTYPES, table)

    assert path == config.PROCESSED_DATA_DIR / Dataset.PHENOTYPES.value
    assert path.read_text(encoding="utf-8-sig").splitlines() == ["GBS ids,α-carotene", "GBS001,0.75"]


def test_starts_with_a_byte_order_mark_for_excel():
    path = CsvWriter(config.PROCESSED_DATA_DIR).write(Dataset.PHENOTYPES, pd.DataFrame({"a": [1]}))

    assert path.read_bytes().startswith(b"\xef\xbb\xbf")


def test_pandas_reads_the_headers_without_the_mark():
    table = pd.DataFrame({"GBS ids": ["GBS001"]})
    path = CsvWriter(config.PROCESSED_DATA_DIR).write(Dataset.PHENOTYPES, table)

    assert list(pd.read_csv(path).columns) == ["GBS ids"]


def test_path_is_where_the_dataset_is_written():
    writer = CsvWriter(config.PROCESSED_DATA_DIR)

    assert writer.path(Dataset.GENOTYPES) == config.PROCESSED_DATA_DIR / "genotypes.csv"
