"""SheetReader: each sheet read as stored, with only the title line and blank columns left out."""

from chile_pepper import config
from chile_pepper.parser.sheets.genotype_sheet_reader import GenotypeSheetReader
from chile_pepper.parser.sheets.phenotype_sheet_reader import PhenotypeSheetReader


def test_phenotypes_keep_the_headers_as_they_are():
    table = PhenotypeSheetReader().read(config.RAW_DATA_FILE)

    assert list(table.columns) == ['GBS ids', 'Name', 'Capsanthin', 'α-carotene', 'β-carotene']


def test_phenotypes_start_at_the_first_variety_not_the_title():
    table = PhenotypeSheetReader().read(config.RAW_DATA_FILE)

    assert table.iloc[0].tolist() == ['GBS001', 'Test Pepper A', 263.21, 0.75, 16.43]
    assert len(table) == 4


def test_values_keep_the_type_excel_stores():
    table = PhenotypeSheetReader().read(config.RAW_DATA_FILE).set_index('GBS ids')

    assert table.loc['GBS010', 'Name'] == 10548
    assert isinstance(table.loc['GBS010', 'Name'], int)
    assert isinstance(table.loc['GBS002', 'α-carotene'], int)


def test_genotypes_keep_every_column_up_to_the_last_header():
    table = GenotypeSheetReader().read(config.RAW_DATA_FILE)

    assert list(table.columns) == [
        'rs#',
        'alleles',
        'chrom',
        'pos',
        'strand',
        'assembly#',
        'center',
        'protLSID',
        'assayLSID',
        'panelLSID',
        'QCcode',
        'GBS001',
        'GBS002',
        'GBS010',
        'GBS011',
    ]


def test_genotypes_keep_na_nn_and_one_letter_alleles_as_text():
    table = GenotypeSheetReader().read(config.RAW_DATA_FILE).set_index('rs#')

    assert table.loc['SCM002812.1_12419', 'assembly#'] == 'NA'
    assert table.loc['SCM002812.1_12419', 'GBS011'] == 'NN'
    assert table.loc['SCM002822.1_200461084', 'alleles'] == 'G'
    assert table.loc['SCM002813.1_5120', 'GBS001'] == 'GC'
