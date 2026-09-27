"""The workbook → one file per sheet."""

from pathlib import Path

from chile_pepper.parser.csv_writer import CsvWriter
from chile_pepper.parser.sheets.genotype_sheet_reader import GenotypeSheetReader
from chile_pepper.parser.sheets.phenotype_sheet_reader import PhenotypeSheetReader
from chile_pepper.parser.sheets.sheet_reader import SheetReader


class ExcelParser:
    """Copies every sheet of the workbook into its own file, through the given writer."""

    readers: tuple[SheetReader, ...] = (PhenotypeSheetReader(), GenotypeSheetReader())

    def __init__(self, writer: CsvWriter):
        self.writer = writer

    def outputs(self) -> list[Path]:
        """The files parse() writes, one per sheet."""
        return [self.writer.path(reader.dataset) for reader in self.readers]

    def parse(self, workbook: Path) -> list[Path]:
        if not workbook.is_file():
            raise FileNotFoundError(f"The workbook is missing: {workbook}")

        return [self.writer.write(reader.dataset, reader.read(workbook)) for reader in self.readers]
