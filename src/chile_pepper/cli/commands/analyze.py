"""Runs the analysis, from the parsed datasets to the project's results."""

from pathlib import Path

import pandas as pd
import typer
from pandas import DataFrame

from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets
from chile_pepper.datasets.output import Output
from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


class Analyze:
    def __init__(self, folder: Path):
        self.loader = DatasetLoader(folder)
        self.writer = CsvWriter(folder)

    def run(self):
        datasets = self._load()
        preprocessed_genotypes = self._preprocess(datasets.genotypes)
        self._similarity(preprocessed_genotypes)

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

    def _preprocess(self, genotypes: pd.DataFrame) -> pd.DataFrame:
        typer.echo('preprocessing genotypes')
        preprocessed = GenotypePreprocessor().run(genotypes)

        self._save(Output.PREPROCESSED_GENOTYPES, preprocessed)

        return preprocessed

    def _similarity(self, genotypes: pd.DataFrame) -> None:
        typer.echo('calculating IBS similarity')

        similarity = IbsSimilarity().run(genotypes)

        self._save(Output.IBS_SIMILARITY, similarity.rename_axis('GBS id'), keep_index=True)

    def _save(self, output: Output, table: DataFrame, keep_index: bool = False) -> None:
        rows, columns = table.shape
        typer.echo(f'  {output.value:16s} {rows:6d} rows × {columns} columns')

        path = self.writer.write(output.value, table, keep_index)
        typer.echo(f'  saved to {path}')
