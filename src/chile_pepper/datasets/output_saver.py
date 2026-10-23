import typer
from pandas import DataFrame

from chile_pepper.datasets.csv_writer import CsvWriter


class OutputSaver:
    def __init__(self):
        self.writer = CsvWriter()

    def save(self, file_name: str, table: DataFrame, keep_index: bool = False) -> None:
        rows, columns = table.shape
        typer.echo(f'  {file_name:16s} {rows:6d} rows × {columns} columns')

        path = self.writer.write(file_name, table, keep_index)
        typer.echo(f'  saved to {path}')
