import typer
from pandas import DataFrame

from chile_pepper.datasets.output import Output
from chile_pepper.datasets.output_saver import OutputSaver
from chile_pepper.preprocessor.genotype_preprocessor import GenotypePreprocessor


class Preprocessing:
    def run(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('preprocessing genotypes')

        preprocessed = GenotypePreprocessor().run(genotypes)

        OutputSaver().save(Output.PREPROCESSED_GENOTYPES, preprocessed)

        return preprocessed
