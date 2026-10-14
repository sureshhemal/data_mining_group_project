"""Preprocessing: the genotypes as numbers, for every objective after it."""

import typer
from pandas import DataFrame

from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.datasets.output import Output
from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor


class Preprocessing:
    """Runs the GenotypePreprocessor on the loaded genotypes and saves the result."""

    def __init__(self, saver: OutputSaver):
        self.saver = saver

    def run(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('preprocessing genotypes')

        preprocessed = GenotypePreprocessor().run(genotypes)

        self.saver.save(Output.PREPROCESSED_GENOTYPES, preprocessed)

        return preprocessed
