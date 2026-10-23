from enum import StrEnum


class Output(StrEnum):
    PREPROCESSED_GENOTYPES = 'preprocessed_genotypes.csv'
    IBS_SIMILARITY = 'ibs_similarity.csv'
    K_MEANS_CLUSTERS = 'k_means_clusters.csv'
    UPGMA_CLUSTERS = 'upgma_clusters.csv'
    SPECTRAL_CLUSTERS = 'spectral_clusters.csv'
    SILHOUETTE_SCORES = 'silhouette_scores.csv'

    def for_k(self, k: int) -> str:
        return self.removesuffix('.csv') + f'_k{k}.csv'
