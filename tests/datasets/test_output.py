"""Output: the file names analyze writes."""

from chile_pepper.datasets.output import Output


def test_each_output_is_its_csv_file_name():
    assert {output.name: output.value for output in Output} == {
        'PREPROCESSED_GENOTYPES': 'preprocessed_genotypes.csv',
        'IBS_SIMILARITY': 'ibs_similarity.csv',
        'PCA_COORDINATES': 'pca_coordinates.csv',
        'PCA_EXPLAINED_VARIANCE': 'pca_explained_variance.csv',
        'K_MEANS_CLUSTERS': 'k_means_clusters.csv',
        'UPGMA_CLUSTERS': 'upgma_clusters.csv',
        'SPECTRAL_CLUSTERS': 'spectral_clusters.csv',
        'SILHOUETTE_SCORES': 'silhouette_scores.csv',
        'ANOMALY_SCORES': 'anomaly_scores.csv',
        'ANOMALY_CONSENSUS': 'anomaly_consensus.csv',
        'ANOMALY_STABILITY': 'anomaly_stability.csv',
        'ANOMALY_SILHOUETTE': 'anomaly_silhouette.csv',
    }


def test_an_output_is_its_file_name_as_a_string():
    assert Output.IBS_SIMILARITY == 'ibs_similarity.csv'
    assert str(Output.IBS_SIMILARITY) == 'ibs_similarity.csv'


def test_for_k_adds_k_before_the_extension():
    assert Output.K_MEANS_CLUSTERS.for_k(3) == 'k_means_clusters_k3.csv'
    assert Output.K_MEANS_CLUSTERS.for_k(10) == 'k_means_clusters_k10.csv'
