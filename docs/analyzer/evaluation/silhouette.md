# Silhouette scores

How well each method's clusters fit, for every K: what goes in, how the score is worked out, and what comes out.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [spectral](../clustering/spectral.md) · **Next:** [relative centroid distance](../anomaly/centroid-distance.md)

The clustering methods only make clusters; none of them says which K is best. The silhouette does: for every variety it compares how close it is to its own cluster with how close it is to the nearest other cluster, and averages that over all varieties. The higher the average, the better the clusters are separated.

## 1. What goes in

**The IBS matrix**, from [IBS similarity](../relatedness/ibs-similarity.md), turned into distances `1 − IBS`, the same as [UPGMA](../clustering/upgma.md) uses. Every method is scored with this one distance, also k-means, which made its clusters with Euclidean distance on the genotypes. So the scores compare the methods with the same ruler.

**The clusters:** the `Clusters` that `Clustering().run()` returns, every method's clusters for every K (see [Clusters](../readme.md#clusters-every-methods-clusters-in-one-place)).

### The step

`Analyze.run()` passes both to step 6:

```python
clusters = Clustering().run(genotypes, ibs_matrix)
Evaluation().run(ibs_matrix, clusters)
```

`Evaluation`, in `cli/pipeline/evaluation.py`, says what it is doing and runs the calculation:

```python
class Evaluation:
    def run(self, ibs_matrix: DataFrame, clusters: Clusters) -> DataFrame:
        typer.echo('scoring the clusters by silhouette')

        return SilhouetteScores().run(ibs_matrix, clusters).save().get()
```

It is a separate step from Clustering: Clustering makes the clusters, Evaluation judges them.

### The class

The calculation is `SilhouetteScores`, in `relatedness/clustering/silhouette_scores.py`:

```python
class SilhouetteScores(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.SILHOUETTE_SCORES
```

- **`class SilhouetteScores(Calculation, Savable)`**: a calculation whose result is saved as it is, like [IBS similarity](../relatedness/ibs-similarity.md). `Calculation` asks for `run()` and gives `get()`; `Savable` asks for `output_file_name()` and gives `save()`, which keeps the row labels (here K).
- **`output_file_name()`**: `silhouette_scores.csv`, one file for all methods and K.

## 2. What happens

For one method at one K, for every variety $x$:

1. **a(x):** the average distance from $x$ to the other varieties **in its own cluster**. Small = it fits in well.
2. **b(x):** the average distance from $x$ to the varieties of each other cluster; the **smallest** of these, the nearest other cluster.
3. **s(x) = (b − a) / max(a, b)**, from −1 to 1:
   - near **1**: much closer to its own cluster than to any other
   - near **0**: on the border between two clusters
   - **below 0**: closer to another cluster than to its own
4. **The score** is the average of s(x) over all varieties.

A variety alone in its cluster has no a(x); its s(x) is 0.

### A tiny example

Four varieties, with these distances (1 − IBS):

|   | A | B | C | D |
|---|---|---|---|---|
| A | 0 | 0.05 | 0.35 | 0.40 |
| B | 0.05 | 0 | 0.30 | 0.35 |
| C | 0.35 | 0.30 | 0 | 0.05 |
| D | 0.40 | 0.35 | 0.05 | 0 |

**Clusters {A, B} and {C, D}:**

| Variety | a | b | s = (b − a) / max(a, b) |
|---|---|---|---|
| A | 0.05 | (0.35 + 0.40) / 2 = 0.375 | 0.325 / 0.375 = **0.867** |
| B | 0.05 | (0.30 + 0.35) / 2 = 0.325 | 0.275 / 0.325 = **0.846** |
| C | 0.05 | (0.35 + 0.30) / 2 = 0.325 | **0.846** |
| D | 0.05 | (0.40 + 0.35) / 2 = 0.375 | **0.867** |

Score: (0.867 + 0.846 + 0.846 + 0.867) / 4 = **0.856**: well separated.

**Clusters {A, C} and {B, D}**, which mix the far varieties: A's own cluster is C at 0.35, but B and D average (0.05 + 0.40) / 2 = 0.225, so s(A) = (0.225 − 0.35) / 0.35 = −0.357. Every variety would fit better in the other cluster, and the score is **−0.429**.

### `run()`, line by line

```python
def run(self, ibs_matrix: pd.DataFrame, clusters: Clusters) -> Self:
    distances = 1 - ibs_matrix

    scores = {
        method: {k: self._silhouette(distances, clusters.of(method, k)) for k in clusters.ks}
        for method in clusters.methods
    }

    self._result = pd.DataFrame(scores).rename_axis('K')

    return self


@staticmethod
def _silhouette(distances: pd.DataFrame, clusters: pd.Series) -> float:
    return silhouette_score(distances, clusters.loc[distances.index], metric='precomputed')
```

**1. `distances = 1 - ibs_matrix`**: IBS is a similarity (1 = identical); the silhouette needs a distance (0 = identical). A new table; `ibs_matrix` is not changed.

**2. `scores = {…}`** scores every method at every K, as a dict of dicts:

- `for method in clusters.methods`: `'k-means'`, `'UPGMA'`, `'spectral'`, in the order they were run.
- `for k in clusters.ks`: 2, 3, …, 10.
- `clusters.of(method, k)`: that method's cluster for each variety, labelled by `GBS id`.

The result looks like `{'k-means': {2: 0.3129, 3: 0.4422, …}, 'UPGMA': {…}, 'spectral': {…}}`.

**3. `_silhouette(distances, clusters)`** scores one method at one K with scikit-learn's `silhouette_score`:

- `metric='precomputed'`: `distances` is already the distance matrix, so it is used as it is.
- `clusters.loc[distances.index]`: puts the clusters in the **same order as the rows of `distances`**. `silhouette_score` matches them by position, not by name, so without this a method that listed the varieties in another order would be scored against the wrong rows.

**4. `pd.DataFrame(scores).rename_axis('K')`**: the outer keys (methods) become the columns, the inner keys (K) the rows. `rename_axis('K')` names the rows, so the saved CSV's first column is headed `K`.

## 3. Our numbers

### The scores

| K | k-means | UPGMA | spectral |
|---|---|---|---|
| 2 | 0.3129 | 0.3796 | 0.3129 |
| **3** | **0.4422** | **0.4422** | **0.4422** |
| 4 | 0.3600 | 0.4310 | 0.3470 |
| 5 | 0.3533 | 0.3686 | 0.3572 |
| 6 | 0.2577 | 0.3395 | 0.2992 |
| 7 | 0.2574 | 0.3128 | 0.1265 |
| 8 | 0.2661 | 0.3168 | 0.1289 |
| 9 | 0.2546 | 0.3077 | 0.1469 |
| 10 | 0.2638 | 0.2968 | 0.1746 |

- **K = 3 is the best K for every method**, at 0.4422. The three methods find the same three clusters there, so they also get the same score.
- **K = 2:** k-means and spectral clustering have the same clusters (66 / 60), so the same score; UPGMA's 105 / 21 scores higher.
- **K ≥ 4: UPGMA scores highest.** It splits off one or two distant varieties at a time, and leaves the large clusters as they were, so most varieties keep their scores. K-means and spectral clustering split large groups, which puts more varieties near a border.
- **Spectral clustering falls to 0.13 – 0.17 from K = 7.**

### Inside the K = 3 score

Three varieties, worked out from the distances:

| Variety | Cluster | a | b (nearest other cluster) | s |
|---|---|---|---|---|
| 20C241 (GBS328) | 3 | 0.149 | 0.371 (cluster 1) | **0.600**, the best fit |
| NuMex Big Jim (GBS001) | 2 | 0.163 | 0.271 (cluster 1) | **0.400** |
| 15C427 (GBS298) | 2 | 0.275 | 0.389 (cluster 3) | **0.291**, the weakest fit |

Averaged per cluster, and over all 126:

| Cluster | Varieties | Average s |
|---|---|---|
| 1 | 60 | 0.451 |
| 2 | 45 | 0.375 |
| 3 | 21 | 0.561 |
| **all** | **126** | (60 × 0.451 + 45 × 0.375 + 21 × 0.561) / 126 = **0.442** |

The 20C breeding lines (cluster 3) are the tightest group; cluster 2 is the loosest, with 15C427, 15C425, 10399 and 10690 its weakest members. **No variety has a negative s**, so at K = 3 no variety would fit better in another cluster.

These per-variety numbers are worked out here for the docs; the step saves only the average per method and K.

## 4. What comes out

**One table:** one row per K, one column per method, each cell the average silhouette.

```
    k-means  UPGMA   spectral
K
2   0.3129   0.3796  0.3129
3   0.4422   0.4422  0.4422
…  (9 rows)
```

`Evaluation().run()` returns it, and saves it as `silhouette_scores.csv`:

```
scoring the clusters by silhouette
  silhouette_scores.csv      9 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/silhouette_scores.csv
```

The file keeps every digit; the tables here are rounded to 4.

**Not included:** each variety's own s(x). It needs a choice of method and K first, so it is left for when K = 3 is agreed.

## 5. What comes with it

- **`Output.SILHOUETTE_SCORES`** = `silhouette_scores.csv`.
- **`cli/pipeline/evaluation.py`:** `Evaluation`, step 6 of `analyze`.
- **No new dependency:** `silhouette_score` is part of scikit-learn.
- **Tests** (`tests/relatedness/clustering/test_silhouette_scores.py`):
  - the score is the average of each variety's s, checked by hand on four varieties
  - clusters that mix far varieties score below 0, and lower than clusters of close ones
  - one row per K and one column per method
  - clusters are matched to the IBS matrix by `GBS id`, not by order
  - the inputs are not changed
  - saved with `K` as the first column
- **Tests** (`tests/cli/pipeline/test_evaluation.py`): Evaluation saves the scores and says what it is doing.
