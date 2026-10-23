from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.sheets.sheet_reader import SheetReader


class PhenotypeSheetReader(SheetReader):
    sheet = 'S1'
    dataset = Dataset.PHENOTYPES
