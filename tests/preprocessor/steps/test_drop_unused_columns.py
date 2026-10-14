"""DropUnusedColumns: the 7 unused HapMap fields go, everything else stays as it was."""

import pandas as pd

from chile_pepper import config
from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader
from chile_pepper.parser.excel_parser import ExcelParser
from chile_pepper.preprocessor.steps.drop_unused_columns import UNUSED_COLUMNS, DropUnusedColumns

KEPT = ['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002']


def genotypes(**overrides):
    """A two-SNP genotype table in the layout of genotypes.csv."""
    table = pd.DataFrame(
        {
            'rs#': ['SCM002812.1_12419', 'SCM002812.1_13303'],
            'alleles': ['G/A', 'C/T'],
            'chrom': ['1', '1'],
            'pos': ['12419', '13303'],
            'strand': ['+', '+'],
            **{column: ['NA', 'NA'] for column in UNUSED_COLUMNS if column != 'strand'},
            'GBS001': ['GG', 'CT'],
            'GBS002': ['AG', 'NN'],
        }
    )
    return table.drop(columns=overrides.get('without', []))


def test_the_unused_columns_are_dropped():
    result = DropUnusedColumns().apply(genotypes())

    assert not set(UNUSED_COLUMNS) & set(result.columns)


def test_every_other_column_stays_in_order():
    result = DropUnusedColumns().apply(genotypes())

    assert list(result.columns) == KEPT


def test_the_rows_and_values_are_unchanged():
    table = genotypes()

    result = DropUnusedColumns().apply(table)

    pd.testing.assert_frame_equal(result, table[KEPT])


def test_the_table_it_is_given_is_not_changed():
    table = genotypes()
    before = table.copy()

    DropUnusedColumns().apply(table)

    pd.testing.assert_frame_equal(table, before)


def test_a_listed_column_that_is_not_there_is_skipped():
    result = DropUnusedColumns().apply(genotypes(without=['QCcode', 'center']))

    assert list(result.columns) == KEPT


def test_it_fits_the_converted_genotypes_file():
    ExcelParser(CsvWriter(config.PROCESSED_DATA_DIR)).parse(config.RAW_DATA_FILE)
    table = DatasetLoader(config.PROCESSED_DATA_DIR).load(Dataset.GENOTYPES)

    result = DropUnusedColumns().apply(table)

    assert list(result.columns) == ['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS010', 'GBS011']
