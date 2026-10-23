"""PrincipalComponents: up to 10 components, never more than the data has."""

from chile_pepper.relatedness.pca.pca_coordinates import PcaCoordinates


def test_ten_components_at_most():
    assert PcaCoordinates.components == 10


def test_no_more_components_than_varieties_or_snps(two_groups):
    coordinates = PcaCoordinates().run(two_groups).get()

    assert len(coordinates.columns) == min(10, 4, 3)
