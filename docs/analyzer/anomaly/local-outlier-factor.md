# Local outlier factor (LOF)

The third anomaly score: how much sparser each variety's neighborhood is than its neighbors' neighborhoods.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [k-NN distance](knn-distance.md) · **Next:** [Isolation Forest](isolation-forest.md)

This is the density-based way to find anomalies. Where [k-NN distance](knn-distance.md) uses one ruler for everyone, LOF compares each variety with its own surroundings.

## 1. What goes in

**The distances 1 − IBS**, as for [k-NN distance](knn-distance.md).

### The class

`LocalOutlierFactor`, in `anomaly/local_outlier_factor.py`, is a `NeighborDetector`, like `KnnDistance`. `AnomalyDetection` runs it twice:

```python
((AnomalyMethod.LOF_5_NEIGHBORS, LocalOutlierFactor(neighbors=5), distances),)
((AnomalyMethod.LOF_10_NEIGHBORS, LocalOutlierFactor(neighbors=10), distances),)
```

Only the 10-neighbor run votes in [the consensus](consensus.md). The 5-neighbor run is kept to show masking.

## 2. What happens

For each variety:

1. **Its neighbors**: its 10 (or 5) closest varieties.
2. **Its density**: how close those neighbors are. Closer neighbors, higher density.
3. **Its neighbors' densities**, worked out the same way.
4. **LOF** = the neighbors' average density ÷ its own density.

| LOF | Means |
|---|---|
| about 1 | as crowded as its neighbors: normal |
| above 1 | sparser than its neighbors; 1.7 means their surroundings are 1.7 times as dense as its own |

### The equations

$d(x, o) = 1 - \text{IBS}(x, o)$ is the distance between two varieties, $N_k(x)$ the $k$ nearest neighbors of $x$, and $d_k(o)$ the distance from $o$ to its own $k$-th nearest neighbor, as in [k-NN distance](knn-distance.md).

**1. The reachability distance** from $x$ to a neighbor $o$:

$$\text{reach}_k(x, o) = \max\big(d_k(o),\ d(x, o)\big)$$

It is never smaller than $o$'s own $k$-th neighbor distance. Inside a dense group, small differences between members then make no difference, so its members all score close to 1.

**2. The local reachability density**, 1 over the average reachability distance to the neighbors:

$$\text{lrd}_k(x) = \left( \frac{1}{|N_k(x)|} \sum_{o \in N_k(x)} \text{reach}_k(x, o) \right)^{-1}$$

**3. The local outlier factor**, the neighbors' average density over its own:

$$\text{LOF}_k(x) = \frac{\dfrac{1}{|N_k(x)|} \sum_{o \in N_k(x)} \text{lrd}_k(o)}{\text{lrd}_k(x)}$$

### Worked by hand

Five varieties on a line, at 0, 2, 4, 6 and 14, with $k = 2$:

| $x$ | $N_2(x)$ | $d_2(x)$ | reachability distances | $\text{lrd}_2(x)$ | $\text{LOF}_2(x)$ |
|---|---|---|---|---|---|
| 0 | 2, 4 | 4 | 2, 4 | 1/3 | 1.0 |
| 2 | 0, 4 | 2 | 4, 2 | 1/3 | 1.0 |
| 4 | 2, 6 | 2 | 2, 4 | 1/3 | 1.0 |
| 6 | 4, 2 | 4 | 2, 4 | 1/3 | 1.0 |
| 14 | 6, 4 | 10 | 8, 10 | 1/9 | **3.0** |

For 14:

- $\text{reach}_2(14, 6) = \max(d_2(6), d(14, 6)) = \max(4, 8) = 8$
- $\text{reach}_2(14, 4) = \max(d_2(4), d(14, 4)) = \max(2, 10) = 10$
- $\text{lrd}_2(14) = 1 / \frac{8 + 10}{2} = 1/9$
- $\text{LOF}_2(14) = \frac{(1/3 + 1/3) / 2}{1/9} = 3.0$: its neighbors' surroundings are three times as dense as its own.

For 2, in the middle of the group: $\text{reach}_2(2, 0) = \max(4, 2) = 4$ and $\text{reach}_2(2, 4) = \max(2, 2) = 2$, so $\text{lrd}_2(2) = 1/3$, the same as its neighbors, and $\text{LOF}_2(2) = 1.0$.

### A tiny example: local, not global

Nine varieties on a line: a tight group at 0, 1, 2 and 3, one variety at 8, and a loose group at 40, 50, 60 and 70. With 3 neighbors:

| | Distance to the 3rd neighbor | LOF |
|---|---|---|
| 8 | 6 on the line | **well above 1** |
| 40 … 70 | 20 on the line | about 1 |

By k-NN distance, the loose group is the most unusual: its neighbors are 20 away. By LOF, 8 is: its neighbors, the tight group, are packed far more closely than it is. LOF asks "unusual for where it is", not "far from everything".

### `run()`, line by line

```python
def run(self, distances: pd.DataFrame) -> Self:
    lof = SklearnLocalOutlierFactor(n_neighbors=self._neighbors_among(len(distances)), metric='precomputed')
    lof.fit(distances.to_numpy())

    self._result = self._scored(-lof.negative_outlier_factor_, distances.index)

    return self
```

**1. `SklearnLocalOutlierFactor(…, metric='precomputed')`**: scikit-learn's LOF, given the distance matrix as it is. It is imported under another name, so our class can be called `LocalOutlierFactor`.

**2. `lof.fit(distances.to_numpy())`** finds the neighbors and works out every density.

**3. `-lof.negative_outlier_factor_`**: scikit-learn stores the LOF with its sign turned, so that lower means more unusual. Turning it back makes higher more unusual, like the other methods.

## 3. Our numbers

Most varieties score close to 1: the median is 1.03.

**10 neighbors**, the one that votes:

| Variety | Cluster | LOF |
|---|---|---|
| Machete (GBS863) | 1 | **1.70** |
| Floral Gem (GBS056) | 2 | 1.48 |
| Mulato (GBS060) | 2 | 1.45 |
| Corcel cult box (GBS227) | 2 | 1.42 |
| Esmerelda Ancho (GBS063) | 2 | 1.40 |
| 15C427 (GBS298) | 2 | 1.38 |
| Durkee Cayenne (GBS908) | 1 | 1.38 |
| 15C425 (GBS296) | 2 | 1.36 |

**5 neighbors** puts a different set on top: Rattlesnake 2.52, Doblon 2.48, Mesilla 2.11, Nematador 2.09 and Mammoth 1.75. Several are in cluster 3, the 20C breeding lines and their relatives, which are so alike that a variety only slightly apart looks sparse next to five near-identical neighbors.

- **Machete is first by a clear gap**, 1.70 against 1.48.
- **15C427 and 15C425 are 6th and 8th with 10 neighbors, but 15th and 20th with 5.** With 5 neighbors, each has the other among them, which hides the pair: masking.
- **LOF is the least stable of the four methods**: the top changes with the number of neighbors. That is why it votes at one setting only, and why [the checks](checks.md) rerun the consensus with the other.

## 4. What comes out

One row per variety, one `score` column: its LOF.

## 5. What comes with it

- **No new dependency:** `LocalOutlierFactor` is part of scikit-learn.
- **Tests** (`tests/anomaly/test_local_outlier_factor.py`):
  - evenly spread varieties score about 1
  - a variety far from the rest scores well above 1
  - it compares a variety with its own neighborhood: one near a tight group outscores a loose group, though k-NN distance ranks them the other way
  - with fewer varieties than neighbors, every other variety is a neighbor
  - one row per variety and one `score` column
  - the input is not changed
