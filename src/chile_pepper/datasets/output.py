from enum import StrEnum


class Output(StrEnum):
    PREPROCESSED_GENOTYPES = 'preprocessed_genotypes.csv'
    IBS_SIMILARITY = 'ibs_similarity.csv'
    PCA_COORDINATES = 'pca_coordinates.csv'
    PCA_EXPLAINED_VARIANCE = 'pca_explained_variance.csv'
    K_MEANS_CLUSTERS = 'k_means_clusters.csv'
    UPGMA_CLUSTERS = 'upgma_clusters.csv'
    SPECTRAL_CLUSTERS = 'spectral_clusters.csv'
    SILHOUETTE_SCORES = 'silhouette_scores.csv'
    ANOMALY_SCORES = 'anomaly_scores.csv'
    ANOMALY_CONSENSUS = 'anomaly_consensus.csv'
    ANOMALY_STABILITY = 'anomaly_stability.csv'
    ANOMALY_SILHOUETTE = 'anomaly_silhouette.csv'

    def for_k(self, k: int) -> str:
        return self.removesuffix('.csv') + f'_k{k}.csv'
