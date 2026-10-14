"""Runs the analysis, from the parsed datasets to the project's results."""

from pathlib import Path

import typer

from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.cli.pipeline.preprocessing import Preprocessing
from chile_pepper.cli.pipeline.relatedness import Relatedness
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets


class Analyze:
    """Loads the data, then runs each part of the pipeline in order (cli/pipeline/)."""

    def __init__(self, folder: Path):
        self.loader = DatasetLoader(folder)
        self.saver = OutputSaver(folder)

    def run(self):
        datasets = self._load()

        genotypes = Preprocessing(self.saver).run(datasets.genotypes)
        Relatedness(self.saver).run(genotypes)

    def _load(self) -> Datasets:
        typer.echo('loading')
        try:
            datasets = self.loader.load_all()
        except FileNotFoundError as error:
            typer.echo(str(error))
            raise typer.Exit(code=1) from None

        for dataset in Dataset:
            rows, columns = datasets[dataset].shape
            typer.echo(f'  {dataset.value:16s} {rows:6d} rows × {columns} columns')

        return datasets
