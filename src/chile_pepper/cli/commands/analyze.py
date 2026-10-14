
"""Runs the analysis, from the parsed datasets to the project's results."""

from pathlib import Path

import pandas as pd
import typer
from pandas import DataFrame

from chile_pepper.datasets.csv_writer import CsvWriter
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets
from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor

# the preprocessed genotypes, written next to the converted files
PREPROCESSED_GENOTYPES = "preprocessed_genotypes.csv"

from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity

class Analyze:
    """Runs every stage of the analysis in order, and says what each one did.

    For now the analysis stops after preprocessing the genotypes; each new stage is added to run().
    """

    def __init__(self, folder: Path):
        self.loader = DatasetLoader(folder)
        self.writer = CsvWriter(folder)

    def run(self):
        datasets = self._load()
        processed = self._preprocess(datasets)
        self._similarity(processed)

    def _load(self) -> Datasets:
        """Load the datasets from their CSV files."""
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

    def _preprocess(self, genotypes: pd.DataFrame) -> pd.DataFrame:
        """The genotypes as numbers, saved so the later stages and notebooks can read them."""
        typer.echo("preprocessing genotypes")
        preprocessed = GenotypePreprocessor().run(genotypes)

        path = self._save_preprocessed_data_to_file(preprocessed)

        rows, columns = preprocessed.shape

        typer.echo(f"  {path.name:16s} {rows:6d} SNPs × {columns} columns")

        return preprocessed

    def _save_preprocessed_data_to_file(self, preprocessed: DataFrame) -> Path:
        return self.writer.write(PREPROCESSED_GENOTYPES, preprocessed)

    def _similarity(self, genotypes: pd.DataFrame) -> None:
        """Calculate and save the IBS similarity matrix."""
        typer.echo("calculating IBS similarity")

        similarity = IbsSimilarity().run(genotypes)

        output = self.writer.write(
            "ibs_similarity.csv",
            similarity.rename_axis("GBS id"),
            keep_index=True,
        )

        typer.echo(
            f"  {output.name}: {similarity.shape[0]} × {similarity.shape[1]}"
        )
        typer.echo(f"  saved to {output}")