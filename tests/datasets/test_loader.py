"""DatasetLoader: each dataset loaded as the text written in its file."""

from dataclasses import fields

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets
from chile_pepper.parser.excel_parser import ExcelParser


@pytest.fixture
def loader():
    """A loader for the datasets parsed from the test workbook."""
    ExcelParser(CsvWriter(config.PROCESSED_DATA_DIR)).parse(config.RAW_DATA_FILE)
    return DatasetLoader(config.PROCESSED_DATA_DIR)


def test_loads_what_the_writer_wrote():
    table = pd.DataFrame({'GBS ids': ['GBS001', 'GBS002'], 'α-carotene': [0.75, 2]}, dtype=object)
    CsvWriter(config.PROCESSED_DATA_DIR).write(Dataset.PHENOTYPES.value, table)

    loaded = DatasetLoader(config.PROCESSED_DATA_DIR).load(Dataset.PHENOTYPES)

    pd.testing.assert_frame_equal(loaded, table.astype(str))


def test_every_value_is_the_text_in_the_file(loader):
    phenotypes = loader.load(Dataset.PHENOTYPES).set_index('GBS ids')

    assert phenotypes.loc['GBS010', 'Name'] == '10548'
    assert phenotypes.loc['GBS001', 'Capsanthin'] == '263.21'
    assert phenotypes.loc['GBS002', 'α-carotene'] == '2'


def test_na_and_nn_stay_text_not_missing(loader):
    genotypes = loader.load(Dataset.GENOTYPES).set_index('rs#')

    assert genotypes.loc['SCM002812.1_12419', 'assembly#'] == 'NA'
    assert genotypes.loc['SCM002812.1_12419', 'GBS011'] == 'NN'
    assert not genotypes.isna().any().any()


def test_headers_are_read_without_the_byte_order_mark(loader):
    assert loader.load(Dataset.PHENOTYPES).columns[0] == 'GBS ids'
    assert loader.load(Dataset.GENOTYPES).columns[0] == 'rs#'


def test_a_missing_dataset_says_how_to_make_it(tmp_path):
    with pytest.raises(FileNotFoundError, match='run `uv run chile-pepper convert`') as error:
        DatasetLoader(tmp_path).load(Dataset.GENOTYPES)

    assert 'genotypes.csv not found' in str(error.value)
    assert str(tmp_path) in str(error.value)


def test_load_all_gives_every_dataset_by_name(loader):
    datasets = loader.load_all()

    assert datasets.phenotypes.columns[0] == 'GBS ids'
    assert datasets.genotypes.columns[0] == 'rs#'


def test_every_dataset_has_an_attribute_named_after_it(loader):
    datasets = loader.load_all()

    assert {field.name for field in fields(Datasets)} == {dataset.name.lower() for dataset in Dataset}
    for dataset in Dataset:
        pd.testing.assert_frame_equal(datasets[dataset], loader.load(dataset))
