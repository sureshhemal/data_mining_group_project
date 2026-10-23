"""Clusters: every method's clusters for every K, and the queries on them."""

import pandas as pd

from chile_pepper.relatedness.clustering.clusters import Clusters

VARIETIES = pd.Index(['GBS001', 'GBS002', 'GBS003', 'GBS004'], name='GBS id')


def table(k: int, *numbers: int) -> pd.DataFrame:
    return pd.DataFrame({f'K={k}': list(numbers)}, index=VARIETIES)


def two_methods_for_k_2_and_3() -> Clusters:
    clusters = Clusters()
    clusters.add('k-means', 2, table(2, 1, 1, 2, 2))
    clusters.add('UPGMA', 2, table(2, 1, 1, 1, 2))
    clusters.add('k-means', 3, table(3, 1, 2, 3, 3))
    clusters.add('UPGMA', 3, table(3, 1, 1, 2, 3))

    return clusters


def test_of_gives_each_varietys_cluster_for_one_method_and_k():
    clusters = two_methods_for_k_2_and_3().of('UPGMA', 2)

    assert clusters.index.equals(VARIETIES)
    assert clusters.tolist() == [1, 1, 1, 2]


def test_members_lists_the_varieties_in_one_cluster():
    clusters = two_methods_for_k_2_and_3()

    assert clusters.members('k-means', 2, 1) == ['GBS001', 'GBS002']
    assert clusters.members('UPGMA', 3, 3) == ['GBS004']


def test_of_variety_gives_its_cluster_for_every_k_and_method():
    where = two_methods_for_k_2_and_3().of_variety('GBS003')

    expected = pd.DataFrame({'k-means': [2, 3], 'UPGMA': [1, 2]}, index=pd.Index([2, 3], name='K'))
    pd.testing.assert_frame_equal(where, expected)


def test_methods_and_ks_in_the_order_they_were_added():
    clusters = two_methods_for_k_2_and_3()

    assert clusters.methods == ['k-means', 'UPGMA']
    assert clusters.ks == [2, 3]


def test_the_table_it_is_given_is_not_changed():
    given = table(2, 1, 1, 2, 2)
    original = given.copy()

    Clusters().add('k-means', 2, given)

    pd.testing.assert_frame_equal(given, original)
