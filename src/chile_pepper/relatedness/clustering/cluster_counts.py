"""The numbers of clusters (K) every clustering method is run with."""

# from 2, because the silhouette needs at least two clusters; up to 10, as the group planned
CLUSTER_COUNTS = range(2, 11)
