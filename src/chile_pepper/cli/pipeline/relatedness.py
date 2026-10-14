"""Objective 1: how genetically similar the varieties are."""

import typer
from pandas import DataFrame

from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


class Relatedness:
    """Runs Objective 1 on the preprocessed genotypes. Planned next: genetic distance, clustering and PCA."""

    def __init__(self, saver: OutputSaver):
        self.saver = saver

    def run(self, genotypes: DataFrame) -> DataFrame:
        return self._similarity(genotypes)

    def _similarity(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('calculating IBS similarity')

        similarity = IbsSimilarity().run(genotypes)

        self.saver.save(Output.IBS_SIMILARITY, similarity.rename_axis('GBS id'), keep_index=True)

        return similarity
