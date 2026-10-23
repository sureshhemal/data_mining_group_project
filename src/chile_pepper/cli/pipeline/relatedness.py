import typer
from pandas import DataFrame

from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


class Relatedness:
    def run(self, genotypes: DataFrame) -> DataFrame:
        return self._similarity(genotypes)

    def _similarity(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('calculating IBS similarity')

        return IbsSimilarity().run(genotypes).save().get()
