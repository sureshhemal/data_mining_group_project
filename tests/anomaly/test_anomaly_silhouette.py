"""AnomalySilhouette: the silhouette of the clusters with and without the anomalies."""

import numpy as np
import pandas as pd

from chile_pepper import config
from chile_pepper.anomaly.anomaly_silhouette import AnomalySilhouette

VARIETIES = pd.Index([f'GBS{number:03d}' for number in range(1, 7)], name='GBS id')


def clusters_of(*numbers: int) -> pd.Series:
    return pd.Series(numbers, index=VARIETIES[: len(numbers)])


def statuses(*names: str) -> pd.DataFrame:
    return pd.DataFrame({'status': names}, index=VARIETIES[: len(names)])


def test_without_a_stray_variety_the_clusters_fit_better(ibs_on_a_line):
    ibs = ibs_on_a_line(0, 1, 2, 7, 12, 13)
    consensus = statuses('normal', 'normal', 'normal', 'strong', 'normal', 'normal')

    result = AnomalySilhouette().run(ibs, clusters_of(1, 1, 1, 2, 2, 2), consensus).get()

    assert result.loc['without the anomalies', 'silhouette'] > result.loc['all varieties', 'silhouette']


def test_strong_and_moderate_are_left_out_but_weak_is_kept(ibs_on_a_line):
    consensus = statuses('strong', 'moderate', 'weak', 'normal', 'normal', 'normal')

    result = AnomalySilhouette().run(ibs_on_a_line(0, 1, 2, 10, 11, 12), clusters_of(1, 1, 1, 2, 2, 2), consensus)

    assert result.get()['count'].to_dict() == {'all varieties': 6, 'without the anomalies': 4}


def test_too_few_clusters_left_give_no_silhouette(ibs_on_a_line):
    consensus = statuses('normal', 'normal', 'normal', 'strong', 'strong', 'strong')

    result = AnomalySilhouette().run(ibs_on_a_line(0, 1, 2, 10, 11, 12), clusters_of(1, 1, 1, 2, 2, 2), consensus)

    assert result.get().loc['all varieties', 'silhouette'] > 0.8
    assert np.isnan(result.get().loc['without the anomalies', 'silhouette'])


def test_input_not_modified(ibs_on_a_line):
    ibs = ibs_on_a_line(0, 1, 2, 7, 12, 13)
    clusters = clusters_of(1, 1, 1, 2, 2, 2)
    consensus = statuses('normal', 'normal', 'normal', 'strong', 'normal', 'normal')
    originals = ibs.copy(), clusters.copy(), consensus.copy()

    AnomalySilhouette().run(ibs, clusters, consensus)

    pd.testing.assert_frame_equal(ibs, originals[0])
    pd.testing.assert_series_equal(clusters, originals[1])
    pd.testing.assert_frame_equal(consensus, originals[2])


def test_saved_with_one_row_for_each_set_of_varieties(ibs_on_a_line):
    consensus = statuses('normal', 'normal', 'normal', 'strong', 'normal', 'normal')

    AnomalySilhouette().run(ibs_on_a_line(0, 1, 2, 7, 12, 13), clusters_of(1, 1, 1, 2, 2, 2), consensus).save()

    lines = (config.PROCESSED_DATA_DIR / 'anomaly_silhouette.csv').read_text(encoding='utf-8-sig').splitlines()
    assert lines[0] == 'varieties scored,count,silhouette'
    assert lines[1].startswith('all varieties,6,')
    assert lines[2].startswith('without the anomalies,5,')
