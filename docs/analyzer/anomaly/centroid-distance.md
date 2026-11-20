# Relative centroid distance

The first of the four anomaly scores: how far each variety is from the centre of its own cluster, compared with how far that cluster's members usually are.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [silhouette](../evaluation/silhouette.md) · **Next:** [k-NN distance](knn-distance.md)

This is the clustering-based way to find anomalies: a variety is unusual if it does not sit well in the cluster it was put in.

## 1. What goes in

**The PCA coordinates**, from [PCA](../relatedness/pca.md): each variety's position on the first 10 principal components. Not the 42,752 SNPs: in that many dimensions every variety is far from every centroid, and distances say less. The 10 components keep the main directions in which the varieties differ.

**The K = 3 clusters**, from UPGMA (see [the step](#the-step)). At K = 3, all three clustering methods find the same groups, so the UPGMA labels stand for all of them.

### The step

`Analyze.run()` passes step 7 everything it needs:

```python
pca_coordinates = Pca().run(genotypes)
clusters = Clustering().run(genotypes, ibs_matrix)
Evaluation().run(ibs_matrix, clusters)
AnomalyDetection().run(genotypes, ibs_matrix, pca_coordinates, clusters)
```

`AnomalyDetection`, in `cli/pipeline/anomaly_detection.py`, lists the methods with the data each one runs on, like `Clustering` does:

```python
labels = clusters.of('UPGMA', 3)
distances = 1 - ibs_matrix

detectors = [
    (AnomalyMethod.CENTROID_DISTANCE, RelativeCentroidDistance(labels), pca_coordinates),
    (AnomalyMethod.KNN_DISTANCE, KnnDistance(neighbors=5), distances),
    (AnomalyMethod.LOF_5_NEIGHBORS, LocalOutlierFactor(neighbors=5), distances),
    (AnomalyMethod.LOF_10_NEIGHBORS, LocalOutlierFactor(neighbors=10), distances),
    (AnomalyMethod.ISOLATION_FOREST, IsolationForest(), genotypes),
]
```

It reads the labels out of `Clusters` and passes a plain Series on, so the `anomaly/` package never imports `relatedness/`.

### The classes

Every method extends `AnomalyDetector`, in `anomaly/anomaly_detector.py`:

```python
class AnomalyDetector(Calculation, ABC):
    @staticmethod
    def _scored(scores, varieties: pd.Index) -> pd.DataFrame:
        return pd.DataFrame({'score': np.asarray(scores, dtype=float)}, index=varieties.rename('GBS id'))
```

- **`Calculation`**: `run()` keeps the result and returns `self`; `get()` returns it.
- **Not `Savable`**: a single method's scores are not saved on their own. [Anomaly scores](consensus.md#1-the-scores-table) saves all of them in one file.
- **`_scored()`**: every method gives the same shape, one row per variety labelled `GBS id` and one column `score`, the higher the more unusual.

## 2. What happens

For each cluster:

1. **The centroid**: the average position of its members.
2. **Each member's distance** to that centroid, straight-line (Euclidean) over the 10 components.
3. **The cluster's typical distance**: the median of its members' distances.
4. **The score** = the distance ÷ the typical distance.

A score of 1 is a typical member, 2 is twice as far out as a typical member.

**Why divide.** Our clusters differ in size and spread. The same distance can be far out in a tight cluster and ordinary in a loose one. Dividing by each cluster's own median puts them on one scale.

**Why the median, not the mean.** One far member pulls the mean up, and so hides itself. The median does not move.

### The equations

Each variety $x$ is a point $(x_1, \dots, x_{10})$, its coordinates on PC1 to PC10. For a cluster $C$ with $|C|$ members:

**The centroid**, the average of its members:

$$\mu_C = \frac{1}{|C|} \sum_{x \in C} x$$

**The distance** of a member $x$ to it:

$$d(x) = \lVert x - \mu_C \rVert = \sqrt{\sum_{j=1}^{10} \left(x_j - \mu_{C,j}\right)^2}$$

**The cluster's typical distance**, the median over its members:

$$m_C = \operatorname{median}_{y \in C} d(y)$$

**The score:**

$$\text{score}(x) = \frac{d(x)}{m_C}$$

For 15C427, in cluster 2: $d = 158.8$ and $m_2 = 73.0$, so $\text{score} = 158.8 / 73.0 = 2.18$.

### A tiny example

Four varieties in one cluster, on a line: 0, 1, 2 and 9.

| | Position | Distance to the centroid (3) | Score (÷ 2.5) |
|---|---|---|---|
| A | 0 | 3 | 1.2 |
| B | 1 | 2 | 0.8 |
| C | 2 | 1 | 0.4 |
| D | 9 | 6 | **2.4** |

The median distance is (2 + 3) / 2 = 2.5. D is 2.4 times as far out as a typical member.

A cluster ten times as spread out, at 100, 110, 120 and 190, gives exactly the same scores.

### `run()`, line by line

```python
def run(self, points: pd.DataFrame) -> Self:
    clusters = self.clusters.loc[points.index]

    centroids = points.groupby(clusters).transform('mean')
    distances = pd.Series(np.linalg.norm(points - centroids, axis=1), index=points.index)
    typical = distances.groupby(clusters).transform('median')

    # a cluster of one variety is its own centroid: 0 / 0
    self._result = self._scored((distances / typical).fillna(0), points.index)

    return self
```

**1. `self.clusters.loc[points.index]`** puts the cluster labels in the same order as the rows of `points`, matched by `GBS id`.

**2. `points.groupby(clusters).transform('mean')`**: for every variety, the centroid of its cluster, as a table of the same shape as `points`.

**3. `np.linalg.norm(points - centroids, axis=1)`**: each row's straight-line distance to its centroid.

**4. `distances.groupby(clusters).transform('median')`**: for every variety, its cluster's median distance.

**5. `(distances / typical).fillna(0)`**: the score. A cluster with one variety has distance 0 and median 0; `fillna(0)` gives it 0, not unusual, since there is nothing to compare it with.

## 3. Our numbers

| Cluster | Varieties | Median distance |
|---|---|---|
| 1 | 60 | 59.3 |
| 2 | 45 | 73.0 |
| 3 | 21 | 85.8 |

The highest scores:

| Variety | Cluster | Distance | Score |
|---|---|---|---|
| 15C427 (GBS298) | 2 | 158.8 | **2.18** |
| 15C425 (GBS296) | 2 | 150.1 | **2.06** |
| NMCA10406 (GBS646) | 1 | | 1.70 |
| NMCA10237 (GBS645) | 1 | | 1.68 |
| 18C490 (GBS669) | 1 | | 1.63 |
| 18C494 (GBS670) | 1 | | 1.62 |

- **15C427 and 15C425 stand out**, at more than twice their cluster's typical distance. After them the scores drop to 1.70 and then fall slowly.
- **Machete is only 20th**, at 1.40. It is far from everything, so it is far from cluster 1's centroid too, but cluster 1 has a wide spread.
- **20C244 (GBS331), at the bottom of cluster 3 in the PCA plot, scores 1.09.** It looks far out on PC1 and PC2, but over 10 components it is a typical member.

## 4. What comes out

A table with one row per variety and one column, `score`. It goes to [anomaly scores](consensus.md#1-the-scores-table) with the other methods' scores.

## 5. What comes with it

- **`AnomalyDetector`** (`anomaly/anomaly_detector.py`): the base class of every method.
- **`AnomalyMethod`** (`anomaly/anomaly_method.py`): the methods' names, and `VOTERS`, the four that vote (see [the consensus](consensus.md)).
- **No new dependency.**
- **Tests** (`tests/anomaly/test_relative_centroid_distance.py`):
  - the score is the distance over the cluster's median, checked by hand on 0, 1, 2 and 9
  - each variety is measured against its own cluster
  - a loose cluster scores the same as a tight one of the same shape
  - a cluster of one variety scores 0
  - clusters are matched to the points by `GBS id`
  - one row per variety and one `score` column
  - the inputs are not changed
