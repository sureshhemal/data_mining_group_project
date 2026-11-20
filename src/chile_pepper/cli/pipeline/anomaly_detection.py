import time

import typer
from pandas import DataFrame

from chile_pepper.anomaly.anomaly_consensus import AnomalyConsensus
from chile_pepper.anomaly.anomaly_detector import AnomalyDetector
from chile_pepper.anomaly.anomaly_method import AnomalyMethod
from chile_pepper.anomaly.anomaly_scores import AnomalyScores
from chile_pepper.anomaly.anomaly_silhouette import AnomalySilhouette
from chile_pepper.anomaly.anomaly_stability import AnomalyStability
from chile_pepper.anomaly.isolation_forest import IsolationForest
from chile_pepper.anomaly.knn_distance import KnnDistance
from chile_pepper.anomaly.local_outlier_factor import LocalOutlierFactor
from chile_pepper.anomaly.relative_centroid_distance import RelativeCentroidDistance
from chile_pepper.relatedness.clustering.clusters import Clusters


class AnomalyDetection:
    def run(
        self, genotypes: DataFrame, ibs_matrix: DataFrame, pca_coordinates: DataFrame, clusters: Clusters
    ) -> DataFrame:
        labels = clusters.of('UPGMA', 3)
        distances = 1 - ibs_matrix

        detectors = [
            (AnomalyMethod.CENTROID_DISTANCE, RelativeCentroidDistance(labels), pca_coordinates),
            (AnomalyMethod.KNN_DISTANCE, KnnDistance(neighbors=5), distances),
            (AnomalyMethod.LOF_5_NEIGHBORS, LocalOutlierFactor(neighbors=5), distances),
            (AnomalyMethod.LOF_10_NEIGHBORS, LocalOutlierFactor(neighbors=10), distances),
            (AnomalyMethod.ISOLATION_FOREST, IsolationForest(), genotypes),
        ]

        typer.echo('scoring the varieties for anomalies')
        scores_by_method = {method: self._timed(method, detector, data) for method, detector, data in detectors}
        scores = AnomalyScores().run(scores_by_method).save().get()

        typer.echo('counting the votes for each variety')
        consensus = AnomalyConsensus().run(scores, ibs_matrix).save().get()

        typer.echo('checking the anomalies')
        AnomalyStability().run(scores, ibs_matrix, genotypes).save()
        AnomalySilhouette().run(ibs_matrix, labels, consensus).save()

        return consensus

    @staticmethod
    def _timed(method: str, detector: AnomalyDetector, data: DataFrame) -> DataFrame:
        start = time.perf_counter()
        scores = detector.run(data).get()
        typer.echo(f'  {method:20s} {(time.perf_counter() - start) * 1000:8.1f} ms')

        return scores
