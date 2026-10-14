
"""Tests for the IBS similarity calculation."""

import numpy as np
import pandas as pd
import pytest

from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


def test_similarity_values():
    """Check IBS scores against manually calculated values."""

    genotypes = pd.DataFrame({
        "rs#": ["SNP1", "SNP2", "SNP3"],
        "GBS001": [2, 1, 2],
        "GBS002": [2, 1, 1],
        "GBS003": [0, 0, 2],
    })

    similarity = IbsSimilarity().run(genotypes)

    # Three varieties produce a 3x3 matrix
    assert similarity.shape == (3, 3)

    # Check manually calculated similarities
    assert similarity.loc["GBS001", "GBS002"] == pytest.approx(5 / 6)
    assert similarity.loc["GBS001", "GBS003"] == pytest.approx(1 / 2)
    assert similarity.loc["GBS002", "GBS003"] == pytest.approx(1 / 3)


def test_matrix_properties():
    """Check symmetry, diagonal values, and similarity range."""

    genotypes = pd.DataFrame({
        "GBS001": [2, 0, 2],
        "GBS002": [2, 0, 0],
        "GBS003": [1, 1, 2],
    })

    similarity = IbsSimilarity().run(genotypes)
    matrix = similarity.to_numpy()

    # The matrix must be symmetric
    assert np.allclose(matrix, matrix.T)

    # Every variety is identical to itself
    assert np.allclose(np.diag(matrix), 1.0)

    # Similarities must be between 0 and 1
    assert np.all((matrix >= 0) & (matrix <= 1))


def test_input_not_modified():
    """The IBS calculation must not change the input DataFrame."""

    genotypes = pd.DataFrame({
        "GBS001": [2, 0, 1],
        "GBS002": [1, 2, 0],
    })

    original = genotypes.copy(deep=True)

    IbsSimilarity().run(genotypes)

    pd.testing.assert_frame_equal(genotypes, original)