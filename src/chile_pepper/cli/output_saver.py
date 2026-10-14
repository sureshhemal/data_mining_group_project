"""Saving what analyze produces, and saying what was saved."""

from pathlib import Path

import typer
from pandas import DataFrame

from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.output import Output


class OutputSaver:
    """Writes each Output to its file, and prints the table's size and where it went.

    Every part of the analyze pipeline saves through one of these, so all of analyze's output reads the same way.
    """

    def __init__(self, folder: Path):
        self.writer = CsvWriter(folder)

    def save(self, output: Output, table: DataFrame, keep_index: bool = False) -> None:
        rows, columns = table.shape
        typer.echo(f'  {output.value:16s} {rows:6d} rows × {columns} columns')

        path = self.writer.write(output.value, table, keep_index)
        typer.echo(f'  saved to {path}')
