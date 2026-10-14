"""Copies the workbook's sheets into CSV files."""

from pathlib import Path

import typer

from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.parser.excel_parser import ExcelParser


class Convert:
    """Writes one CSV file per sheet, every value exactly as the workbook stores it."""

    def __init__(self, workbook: Path, folder: Path, force: bool = False):
        self.workbook = workbook
        self.parser = ExcelParser(CsvWriter(folder))
        self.force = force

    def run(self):
        """Write the files, then say what was written."""
        self._confirm_replacing()

        typer.echo(f'converting {self.workbook.name}')
        for path in self.parser.parse(self.workbook):
            typer.echo(f'  {path.name:16s} {self._rows(path):6d} rows')

    def _confirm_replacing(self):
        """Files already written are about to be replaced, so ask first."""
        written = [path for path in self.parser.outputs() if path.exists()]

        if not written or self.force:
            return

        typer.echo(f'This replaces {len(written)} files in {written[0].parent}.')
        typer.confirm('Continue?', abort=True)

    @staticmethod
    def _rows(path: Path) -> int:
        """Data rows in a CSV file, not counting the header."""
        with path.open(encoding='utf-8-sig') as file:
            return sum(1 for _ in file) - 1
