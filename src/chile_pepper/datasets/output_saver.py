"""Saving what analyze produces, and saying what was saved."""

import typer
from pandas import DataFrame

from chile_pepper.datasets.csv_writer import CsvWriter


class OutputSaver:
    """Writes a table to its file, and prints the table's size and where it went.

    Every part of the analyze pipeline saves through one of these, so all of analyze's output reads the same way.
    The file name is an Output, or a name made from one, such as `Output.K_MEANS_CLUSTERS.for_k(3)`.
    """

    def __init__(self):
        self.writer = CsvWriter()

    def save(self, file_name: str, table: DataFrame, keep_index: bool = False) -> None:
        rows, columns = table.shape
        typer.echo(f'  {file_name:16s} {rows:6d} rows × {columns} columns')

        path = self.writer.write(file_name, table, keep_index)
        typer.echo(f'  saved to {path}')
