"""GenotypePreprocessor: every step, in order, on the table the one before it returned."""

import pandas as pd

from chile_pepper import config
from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader
from chile_pepper.parser.excel_parser import ExcelParser
from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor
from chile_pepper.preprocessor.steps.categorize_genotypes import CategorizeGenotypes
from chile_pepper.preprocessor.steps.drop_unusable_snps import DropUnusableSnps
from chile_pepper.preprocessor.steps.drop_unused_columns import DropUnusedColumns
from chile_pepper.preprocessor.steps.encode_genotypes import EncodeGenotypes
from chile_pepper.preprocessor.steps.step import Step


class AddColumn(Step):
    """A stand-in step that records the order steps ran in."""

    def __init__(self, name):
        self.name = name

    def apply(self, table):
        return table.assign(**{self.name: len(table.columns)})


def converted_genotypes():
    ExcelParser(CsvWriter(config.PROCESSED_DATA_DIR)).parse(config.RAW_DATA_FILE)
    return DatasetLoader(config.PROCESSED_DATA_DIR).load(Dataset.GENOTYPES)


def test_the_steps_in_order():
    assert [type(step) for step in GenotypePreprocessor.steps] == [
        DropUnusedColumns,
        CategorizeGenotypes,
        DropUnusableSnps,
        EncodeGenotypes,
    ]


def test_run_gives_every_usable_snp_as_numbers():
    result = GenotypePreprocessor().run(converted_genotypes()).set_index('rs#')
    varieties = ['GBS001', 'GBS002', 'GBS010', 'GBS011']

    assert list(result.columns) == ['alleles', 'chrom', 'pos', *varieties]
    assert 'SCM002812.1_12419' not in result.index  # GBS011 is NN there
    assert result.loc['SCM002812.1_13303', varieties].tolist() == [1, 2, 2, 0]  # C/T: CT, CC, CC, TT
    assert result.loc['SCM002813.1_5120', varieties].tolist() == [1, 2, 0, 2]  # C/G: GC, CC, GG, CC


def test_the_encoding_counts_common_alleles():
    encoder = GenotypePreprocessor.steps[-1]

    assert encoder.numbers == {
        GenotypeCategory.BOTH_COMMON: 2,
        GenotypeCategory.BOTH_RARE: 0,
        GenotypeCategory.MIXED: 1,
    }


def test_each_step_gets_the_table_the_one_before_it_returned(monkeypatch):
    monkeypatch.setattr(GenotypePreprocessor, 'steps', (AddColumn('first'), AddColumn('second')))

    result = GenotypePreprocessor().run(pd.DataFrame({'rs#': ['x']}))

    assert result.to_dict('records') == [{'rs#': 'x', 'first': 1, 'second': 2}]


def test_the_table_it_is_given_is_not_changed():
    genotypes = converted_genotypes()
    before = genotypes.copy()

    GenotypePreprocessor().run(genotypes)

    pd.testing.assert_frame_equal(genotypes, before)
