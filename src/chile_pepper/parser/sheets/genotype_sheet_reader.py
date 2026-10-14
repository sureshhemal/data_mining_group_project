"""Reading sheet S2 of the NMSU workbook."""

from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.sheets.sheet_reader import SheetReader


class GenotypeSheetReader(SheetReader):
    """Sheet S2: SNP genotypes, one row per SNP and one column per variety."""

    sheet = 'S2'
    dataset = Dataset.GENOTYPES
