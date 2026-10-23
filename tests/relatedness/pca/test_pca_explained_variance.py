"""PcaExplainedVariance: the share of the variation each principal component explains."""

import pandas as pd
import pytest

from chile_pepper.relatedness.pca.pca_explained_variance import PcaExplainedVariance


def test_shares_go_from_the_largest_down(two_groups):
    shares = PcaExplainedVariance().run(two_groups).get()['explained variance']

    assert shares.is_monotonic_decreasing
    assert shares['PC1'] > 0.9


def test_all_components_together_explain_all_the_variation(two_groups):
    shares = PcaExplainedVariance().run(two_groups).get()['explained variance']

    assert shares.sum() == pytest.approx(1)


def test_one_row_per_component(two_groups):
    shares = PcaExplainedVariance().run(two_groups).get()

    assert shares.index.name == 'PC'
    assert shares.index.tolist() == ['PC1', 'PC2', 'PC3']
    assert shares.columns.tolist() == ['explained variance']


def test_input_not_modified(two_groups):
    original = two_groups.copy()

    PcaExplainedVariance().run(two_groups)

    pd.testing.assert_frame_equal(two_groups, original)


def test_saved_to_its_file():
    assert PcaExplainedVariance().output_file_name() == 'pca_explained_variance.csv'
