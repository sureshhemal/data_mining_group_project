# k-NN distance

The second anomaly score: how far each variety is from its 5th closest relative.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [relative centroid distance](centroid-distance.md) · **Next:** [LOF](local-outlier-factor.md)

This is the distance-based way to find anomalies: a variety is unusual if even its closest relatives are far away. It does not use the clusters.

## 1. What goes in

**The distances 1 − IBS**, from [IBS similarity](../relatedness/ibs-similarity.md): for every pair of varieties, the share of allele copies they do not have in common. 0 is identical.

### The class

`KnnDistance`, in `anomaly/knn_distance.py`, extends `NeighborDetector`, which is shared with [LOF](local-outlier-factor.md):

```python
class NeighborDetector(AnomalyDetector, ABC):
    def __init__(self, neighbors: int):
        self.neighbors = neighbors

    def _neighbors_among(self, varieties: int) -> int:
        return min(self.neighbors, varieties - 1)
```

- **`neighbors`**, not `k`: in this project `k` is always the number of clusters.
- **`_neighbors_among()`**: a variety has only n − 1 others, so with fewer varieties than neighbors every other variety is a neighbor. It matters only for small test data.

`AnomalyDetection` runs it with 5 neighbors.

## 2. What happens

For each variety:

1. Sort the other varieties from closest to farthest.
2. The score is the distance to the **5th**.

**Why the 5th and not the 1st.** Two distinct varieties that are close to each other have each other as their 1st neighbor, so the 1st says they are normal. The 5th reaches past a small group.

### The equations

The distance between two varieties $x$ and $y$:

$$d(x, y) = 1 - \text{IBS}(x, y)$$

Sort the distances from $x$ to every **other** variety, $d_{(1)}(x) \le d_{(2)}(x) \le \dots \le d_{(n-1)}(x)$. The score is the $k$-th of them, with $k = 5$ neighbors:

$$\text{score}(x) = d_k(x) = d_{(k)}(x)$$

When there are fewer varieties than neighbors, $k$ becomes $n - 1$, the farthest other variety.

For Machete, the five closest are at 0.216, 0.219, 0.226, 0.227 and 0.228, so $d_5 = 0.228$.

### A tiny example

Six varieties on a line, at 0, 1, 2, 3, 15 and 16 (a distance of 1 on the line is 0.05):

| | 1st nearest | 2nd nearest |
|---|---|---|
| 0 | 0.05 | 0.10 |
| 1, 2 | 0.05 | 0.05 |
| 3 | 0.05 | 0.10 |
| 15, 16 | 0.05 | **0.60** |

With 1 neighbor, the pair at 15 and 16 scores like everyone else. With 2, it stands out. This is **masking**: two anomalies hiding each other.

### `run()`, line by line

```python
def run(self, distances: pd.DataFrame) -> Self:
    knn = NearestNeighbors(n_neighbors=self._neighbors_among(len(distances)), metric='precomputed')
    nearest, _ = knn.fit(distances.to_numpy()).kneighbors()

    self._result = self._scored(nearest[:, -1], distances.index)

    return self
```

**1. `NearestNeighbors(n_neighbors=…, metric='precomputed')`**: scikit-learn's neighbor search, given the distance matrix as it is, like [LOF](local-outlier-factor.md).

**2. `.fit(distances.to_numpy()).kneighbors()`**: for every variety, the distances to its 5 nearest neighbors, sorted from closest; `_` is their positions, not needed here. Called without an argument, `kneighbors()` leaves each variety out of its own neighbors, so a variety's 0 distance to itself is never counted.

**3. `nearest[:, -1]`**: the last of the 5 for each variety, its 5th nearest neighbor: the score.

## 3. Our numbers

The typical variety's 5th nearest relative is at 0.122. NuMex Big Jim's five closest are at 0.042, 0.056, 0.068, 0.068 and **0.069**.

| Variety | Cluster | 1st | 5th: the score |
|---|---|---|---|
| 15C427 (GBS298) | 2 | 0.067 | **0.264** |
| 15C425 (GBS296) | 2 | 0.067 | **0.253** |
| Machete (GBS863) | 1 | 0.216 | **0.228** |
| Costeno Amarillo 10988 (GBS223) | 2 | | 0.195 |
| 10690 (GBS300) | 2 | | 0.195 |
| 10399 (GBS301) | 2 | | 0.192 |

- **15C427 and 15C425 are a pair.** Each one's 1st neighbor is the other, at 0.067, as close as typical relatives. The 2nd is already at 0.25. Scored on the 1st neighbor, they would look normal.
- **Machete is alone.** Even its closest relative is at 0.216, so its 1st and 5th neighbors are almost the same distance away.
- After these three the scores drop from 0.228 to 0.195.

## 4. What comes out

One row per variety, one `score` column: the distance to its 5th nearest neighbor.

## 5. What comes with it

- **`NeighborDetector`** (`anomaly/anomaly_detector.py`): keeps `neighbors`, and limits it to the varieties there are.
- **No new dependency:** `NearestNeighbors` is part of scikit-learn.
- **Tests** (`tests/anomaly/test_knn_distance.py`):
  - the score is the distance to the k-th nearest neighbor, checked by hand
  - a variety is not its own neighbor
  - a distinct pair hides with 1 neighbor and shows with 2
  - with fewer varieties than neighbors, the farthest other one is used
  - one row per variety and one `score` column
  - the input is not changed
