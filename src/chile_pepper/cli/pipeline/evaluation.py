import typer
from pandas import DataFrame

from chile_pepper.relatedness.clustering.clusters import Clusters
from chile_pepper.relatedness.clustering.silhouette_scores import SilhouetteScores


class Evaluation:
    def run(self, ibs_matrix: DataFrame, clusters: Clusters) -> DataFrame:
        typer.echo('scoring the clusters by silhouette')

        return SilhouetteScores().run(ibs_matrix, clusters).save().get()
