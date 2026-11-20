from enum import StrEnum


class AnomalyMethod(StrEnum):
    CENTROID_DISTANCE = 'centroid distance'
    KNN_DISTANCE = 'k-NN distance'
    LOF_5_NEIGHBORS = 'LOF (5 neighbors)'
    LOF_10_NEIGHBORS = 'LOF (10 neighbors)'
    ISOLATION_FOREST = 'isolation forest'


# one vote per method, so LOF votes once, with 10 neighbors
VOTERS = (
    AnomalyMethod.CENTROID_DISTANCE,
    AnomalyMethod.KNN_DISTANCE,
    AnomalyMethod.LOF_10_NEIGHBORS,
    AnomalyMethod.ISOLATION_FOREST,
)
