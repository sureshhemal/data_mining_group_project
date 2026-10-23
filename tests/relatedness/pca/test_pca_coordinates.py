"""PcaCoordinates: each variety's position on the principal components."""

import numpy as np
import pandas as pd

from chile_pepper.relatedness.pca.pca_coordinates import PcaCoordinates


def test_pc1_separates_the_two_groups(two_groups):
    pc1 = PcaCoordinates().run(two_groups).get()['PC1']

    assert np.sign(pc1['GBS001']) == np.sign(pc1['GBS002'])
    assert np.sign(pc1['GBS003']) == np.sign(pc1['GBS004'])
    assert np.sign(pc1['GBS001']) != np.sign(pc1['GBS003'])


def test_each_component_is_centred_on_0(two_groups):
    coordinates = PcaCoordinates().run(two_groups).get()

    assert np.allclose(coordinates.mean(), 0)


def test_one_row_per_variety_and_one_column_per_component(two_groups):
    coordinates = PcaCoordinates().run(two_groups).get()

    assert coordinates.index.name == 'GBS id'
    assert coordinates.index.tolist() == ['GBS001', 'GBS002', 'GBS003', 'GBS004']
    assert coordinates.columns.tolist() == ['PC1', 'PC2', 'PC3']


def test_input_not_modified(two_groups):
    original = two_groups.copy()

    PcaCoordinates().run(two_groups)

    pd.testing.assert_frame_equal(two_groups, original)


def test_saved_to_its_file():
    assert PcaCoordinates().output_file_name() == 'pca_coordinates.csv'
