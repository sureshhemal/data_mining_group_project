import typer
from pandas import DataFrame

from chile_pepper.relatedness.clustering.cluster_counts import CLUSTER_COUNTS
from chile_pepper.relatedness.clustering.k_means_clustering import KMeansClustering
from chile_pepper.relatedness.clustering.spectral_graph_clustering import SpectralGraphClustering
from chile_pepper.relatedness.clustering.upgma_clustering import UpgmaClustering


class Clustering:
    def run(self, genotypes: DataFrame, ibs_matrix: DataFrame) -> dict[int, dict[str, DataFrame]]:
        methods = [
            ('k-means', KMeansClustering, genotypes),
            ('UPGMA', UpgmaClustering, ibs_matrix),
            ('spectral', SpectralGraphClustering, ibs_matrix),
        ]

        clusters = {}
        for k in CLUSTER_COUNTS:
            typer.echo(f'clustering into {k} clusters')
            clusters[k] = {name: method(k).run(data).save().get() for name, method, data in methods}

        return clusters
