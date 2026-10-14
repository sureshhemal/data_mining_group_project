"""Reading sheet S1 of the NMSU workbook."""

from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.sheets.sheet_reader import SheetReader


class PhenotypeSheetReader(SheetReader):
    """Sheet S1: carotenoid content, one row per variety."""

    sheet = 'S1'
    dataset = Dataset.PHENOTYPES
