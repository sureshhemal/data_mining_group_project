"""Runs the analysis, from the parsed datasets to the project's results."""

from pathlib import Path

import typer

from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets


class Analyze:
    """Runs every stage of the analysis in order, and says what each one did.

    For now the analysis stops after loading the datasets; each new stage is added to run().
    """

    def __init__(self, folder: Path):
        self.loader = DatasetLoader(folder)

    def run(self):
        self._load()

    def _load(self) -> Datasets:
        """Every dataset, as the text written in its file. A missing one is explained, not thrown."""
        typer.echo("loading")
        try:
            datasets = self.loader.load_all()
        except FileNotFoundError as error:
            typer.echo(str(error))
            raise typer.Exit(code=1)

        for dataset in Dataset:
            rows, columns = datasets[dataset].shape
            typer.echo(f"  {dataset.value:16s} {rows:6d} rows × {columns} columns")

        return datasets
