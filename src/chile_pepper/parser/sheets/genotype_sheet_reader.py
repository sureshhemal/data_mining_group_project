from chile_pepper.datasets.dataset import Dataset
from chile_pepper.parser.sheets.sheet_reader import SheetReader


class GenotypeSheetReader(SheetReader):
    sheet = 'S2'
    dataset = Dataset.GENOTYPES
