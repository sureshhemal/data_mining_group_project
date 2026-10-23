"""SavableByCluster: save() writes the clusters grouped, one column per cluster; get() keeps one row per variety."""

import pandas as pd

from chile_pepper import config
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable_by_cluster import SavableByCluster


def one_row_per_variety() -> pd.DataFrame:
    return pd.DataFrame(
        {'K=2': [2, 1, 1, 2, 1]},
        index=pd.Index(['GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005'], name='GBS id'),
    )


class FixedClusters(SavableByCluster):
    def output_file_name(self) -> str:
        return Output.K_MEANS_CLUSTERS.for_k(2)

    def get(self) -> pd.DataFrame:
        return one_row_per_variety()


def test_save_writes_one_column_per_cluster_listing_its_varieties():
    FixedClusters().save()

    path = config.PROCESSED_DATA_DIR / 'k_means_clusters_k2.csv'
    assert path.read_text(encoding='utf-8-sig').splitlines() == [
        '1,2',
        'GBS002,GBS001',
        'GBS003,GBS004',
        'GBS005,',
    ]


def test_save_returns_the_object_and_get_still_gives_one_row_per_variety():
    clusters = FixedClusters()

    assert clusters.save() is clusters
    pd.testing.assert_frame_equal(clusters.get(), one_row_per_variety())
