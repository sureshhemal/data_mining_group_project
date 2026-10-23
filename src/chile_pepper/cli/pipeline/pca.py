import typer
from pandas import DataFrame

from chile_pepper.relatedness.pca.pca_coordinates import PcaCoordinates
from chile_pepper.relatedness.pca.pca_explained_variance import PcaExplainedVariance


class Pca:
    def run(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('calculating principal components')

        coordinates = PcaCoordinates().run(genotypes).save().get()
        PcaExplainedVariance().run(genotypes).save()

        return coordinates
