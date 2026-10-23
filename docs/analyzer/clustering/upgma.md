# UPGMA clustering

What UPGMA needs as input, what it does with it, and what it gives back.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [k-means](k-means.md) · **Next:** [spectral](spectral.md)

UPGMA is short for **Unweighted Pair Group Method with Arithmetic mean**: hierarchical clustering with average linkage. It does not look for K groups directly. It builds one family tree (a dendrogram) of all 126 varieties, and the K clusters are a cut through that tree.

## 1. What goes in

**The IBS matrix:** the table from [IBS similarity](../relatedness/ibs-similarity.md). One row and one column per variety, each cell the share of allele copies the two have in common, from 0 to 1:

```
        GBS001  GBS002  …
GBS id
GBS001  1.0000  0.9102  …
GBS002  0.9102  1.0000  …
… (126 × 126)
```

UPGMA only needs to know **how far apart each pair of varieties is**. It never needs a variety's coordinates, so unlike [k-means](k-means.md) it does not use the genotypes at all. That is also why it can use IBS, the same measure of relatedness as the rest of the analysis.

**The K values to try:** 2, 3, …, 10, from `CLUSTER_COUNTS`, the same as every other method.

### The class

The code is `UpgmaClustering`, in `relatedness/clustering/upgma_clustering.py`. Before `run()`:

```python
class UpgmaClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.UPGMA_CLUSTERS.for_k(self.k)
```

- **`class UpgmaClustering(ClusteringMethod)`**: a clustering method, the same as `KMeansClustering`. From `ClusteringMethod` it gets `__init__(self, k)`, so `UpgmaClustering(3)` makes 3 clusters; `get()`; a `save()` that writes the clusters grouped; and `_numbered_by_size()`. [k-means](k-means.md#the-class) shows the base class.
- **`output_file_name()`**: the file for this K, `upgma_clusters_k3.csv` for K = 3.

### Similarity to distance

The first line of `run()` turns the similarity into a distance:

```python
def run(self, ibs_matrix: pd.DataFrame) -> Self:
    distances = 1 - ibs_matrix
```

UPGMA joins the **closest** varieties first, so it needs a distance: small for alike, large for different. IBS is the other way round, so `1 - ibs_matrix` flips it. Each cell is subtracted from 1, and the row and column labels are kept:

| | IBS | 1 − IBS |
|---|---|---|
| a variety with itself | 1 | 0 |
| AZ-20 (GBS924) and Jalacho (GBS925), the most alike pair | 0.9910 | 0.0090 |
| NuMex Big Jim (GBS001) and Sandia (GBS002) | 0.9102 | 0.0898 |
| GBS301 and GBS359, the least alike pair | 0.5701 | 0.4299 |

1 − IBS is the share of allele copies **not** in common: $\sum_j |x_j - y_j| \,/\, (2 \times 42{,}752)$. It adds the differences as they are. Euclidean distance, which k-means uses, squares them first, so there a 2 vs 0 SNP counts four times a 2 vs 1 instead of twice.

`1 - ibs_matrix` returns a new table, so `ibs_matrix` itself is not changed.

## 2. What happens

1. **Start:** 126 clusters, one variety in each.
2. **Merge** the two closest clusters into one. The distance at which they merge is the **height** of that join in the tree.
3. **Update** the distance from the new cluster to every other cluster: the **average** of all variety-to-variety distances between them.
4. **Repeat** until one cluster is left: 125 merges.
5. **Cut** the tree where K branches remain. Each branch is one cluster.

**Unweighted** means every **variety** counts the same in the average: a cluster of 40 varieties brings 40 distances, not one vote.

### A tiny example

Four varieties, A to D:

|   | A | B | C | D |
|---|---|---|---|---|
| A | 0 | **0.10** | 0.40 | 0.42 |
| B | 0.10 | 0 | 0.38 | 0.40 |
| C | 0.40 | 0.38 | 0 | 0.20 |
| D | 0.42 | 0.40 | 0.20 | 0 |

| Merge | Closest pair | Height | New distances |
|---|---|---|---|
| 1 | A and B | 0.10 | AB to C = (0.40 + 0.38) / 2 = 0.39, AB to D = (0.42 + 0.40) / 2 = 0.41 |
| 2 | C and D | 0.20 | AB to CD = (0.40 + 0.42 + 0.38 + 0.40) / 4 = 0.40 |
| 3 | AB and CD | 0.40 | one cluster left |

```
        ┌──────── 0.40 ────────┐
   ┌─ 0.10 ─┐             ┌─ 0.20 ─┐
   A        B             C        D
```

- Cut for K = 2: {A, B} and {C, D}
- Cut for K = 3: {A, B}, {C} and {D}

### How it differs from k-means

- **The clusters are nested.** Every K is a cut through the same tree, so going from K to K + 1 splits exactly **one** cluster in two and leaves the rest as they are. K-means starts again for every K, so varieties can move between groups.
- **No randomness.** There is no starting point to choose, so there is no `n_init` or `random_state`: the same IBS matrix always gives the same tree.
- **A merge is never undone.** Two varieties joined early stay together at every K.
- **No average variety.** Only distances are averaged, never genotypes, so clusters do not need to be round or of similar size.

**Numbered by size:** the labels from scikit-learn are arbitrary, so the clusters are renumbered **1 = largest, 2 = next, …** by `_numbered_by_size()`, which UPGMA and k-means both get from `ClusteringMethod`. That way the same group has the same number in every method's file. [k-means](k-means.md#the-rest-of-run-line-by-line) explains it line by line.

### The rest of `run()`, line by line

After the flip to distances (section 1):

```python
upgma = AgglomerativeClustering(n_clusters=self.k, metric='precomputed', linkage='average')
labels = upgma.fit_predict(distances)

self._result = self._numbered_by_size(labels, distances.index)

return self
```

**1. `upgma = AgglomerativeClustering(...)`** sets up scikit-learn's hierarchical clustering without running it. "Agglomerative" means bottom-up: from single varieties, merging.

- `n_clusters=self.k`: where to cut the tree, so that K clusters remain.
- `metric='precomputed'`: the table given is **already the distances**. Without it, scikit-learn would treat each row as a point and work out Euclidean distances between the rows.
- `linkage='average'`: distance between two clusters = the average of all variety-to-variety distances. This is what makes it UPGMA. The default is `'ward'`, which needs points, not distances.

**2. `labels = upgma.fit_predict(distances)`** builds the tree, cuts it, and gives one label per row, in the order of `distances`:

```
[0, 0, 1, 0, 2, …]
```

**3. `self._result = self._numbered_by_size(labels, distances.index)`** puts the `GBS id`s back next to the labels, renumbers the clusters from the largest, and makes a one-column table `K={k}`. `distances.index` holds the `GBS id`s, in the same order as the labels.

**4. `return self`**, so the chain can go on:

```python
UpgmaClustering(3).run(ibs_matrix).save().get()
```

## 3. The equations, with our numbers

**Distance between two varieties** $x$ and $y$:

$$
d(x, y) = 1 - IBS(x, y)
$$

**Distance between two clusters** $A$ and $B$, the average over every pair with one variety from each:

$$
d(A, B) = \frac{1}{|A|\,|B|} \sum_{x \in A} \sum_{y \in B} d(x, y)
$$

**After merging** $A$ and $B$, the distance to any other cluster $C$ does not need all the pairs again. It is the two old distances, each weighted by its number of varieties:

$$
d(A \cup B, C) = \frac{|A| \, d(A, C) + |B| \, d(B, C)}{|A| + |B|}
$$

Weighting by $|A|$ and $|B|$ is what "unweighted" means: each variety counts once, so the bigger cluster has more say. (WPGMA, the weighted version, would use $\tfrac{1}{2}$ for both.)

### The first merges

The tree starts with the most alike pairs:

| Merge | Joins | Height |
|---|---|---|
| 1 | AZ-20 (GBS924) and Jalacho (GBS925) | 0.0090 |
| 2 | 18C490 (GBS669) and 18C500 (GBS672) | 0.0119 |
| 3 | GBS031 and GBS048 | 0.0127 |
| 4 | 18C498 (GBS671) joins 18C490 + 18C500 | 0.0129 |
| 5 | 18C494 (GBS670) joins those three | 0.0132 |

Merges 2, 4 and 5 grow one family of near-identical 18C breeding lines, one variety at a time. Merge 4's height is the average of 18C498's distances to the two lines already there.

### The last merges, and where each K cuts

Average linkage only ever merges at the same or a greater height, so cutting for K means undoing the last K − 1 merges. The last ten:

| Height | Merge makes a cluster of | Cut below it gives K = | Cluster sizes |
|---|---|---|---|
| 0.3558 | 126 (105 + 21) | 2 | 105, 21 |
| 0.2987 | 105 (60 + 45) | 3 | 60, 45, 21 |
| 0.2750 | 45 (43 + 2) | 4 | 60, 43, 21, 2 |
| 0.2375 | 60 (59 + 1) | 5 | 59, 43, 21, 2, 1 |
| 0.2160 | 59 (57 + 2) | 6 | 57, 43, 21, 2, 2, 1 |
| 0.2150 | 43 (33 + 10) | 7 | 57, 33, 21, 10, 2, 2, 1 |
| 0.2036 | 10 (6 + 4) | 8 | 57, 33, 21, 6, 4, 2, 2, 1 |
| 0.2001 | 21 (11 + 10) | 9 | 57, 33, 11, 10, 6, 4, 2, 2, 1 |
| 0.1993 | 33 (32 + 1) | 10 | 57, 32, 11, 10, 6, 4, 2, 2, 1, 1 |

Read from the top: each K splits exactly one cluster of the K before.

The top merge, checked with the update equation. At K = 3, the clusters of 60 (1), 45 (2) and 21 (3) have these average distances:

| | cluster 1 (60) | cluster 2 (45) | cluster 3 (21) |
|---|---|---|---|
| cluster 1 (60) | 0.1645 | 0.2987 | 0.3469 |
| cluster 2 (45) | | 0.1872 | 0.3677 |
| cluster 3 (21) | | | 0.1521 |

The diagonal is the average within a cluster, between two of its own varieties; every one is well below the distances between clusters. The closest two clusters, 1 and 2 at 0.2987, merge first: that is the height in the table above. Then the new cluster of 105 joins cluster 3 at

$$
d(1 \cup 2,\ 3) = \frac{60 \times 0.3469 + 45 \times 0.3677}{60 + 45} = 0.3558
$$

### What the cuts show

- **K = 3 is the same as k-means.** The same 60, 45 and 21 varieties, in the same numbered clusters: the paprika, cayenne, pimiento and NMCA lines (1), the NuMex green chiles and jalapeños (2), and the 20C breeding lines (3). NuMex Big Jim and Sandia are both in cluster 2.
- **K = 2 is not.** UPGMA first separates the 21 breeding lines from the rest (105 / 21), because they are the farthest group on average (0.3558). K-means splits 66 / 60.
- **From K = 4, UPGMA splits off a few varieties** rather than another large group: 15C425 and 15C427 at K = 4, Machete at K = 5, NMCA10406 and Godfathers Pizza – 10855 at K = 6. These are varieties far from everything else, and average linkage leaves them to the last. K-means, which looks for tight groups around a centre, splits a large group in two instead (60, 25, 21, 20 at K = 4).

Which K fits best is not decided here: that is the [silhouette](../evaluation/silhouette.md)'s job, in a separate step.

## 4. What comes out

**One table per K**, the same as k-means: one row per variety, one column `K={k}`, 1 being the largest cluster.

```
        K=3
GBS id
GBS001  2
GBS002  2
…  (126 rows)
```

`Clustering` runs it with the IBS matrix, after k-means for the same K:

```python
methods = [
    ('k-means', KMeansClustering, genotypes),
    ('UPGMA', UpgmaClustering, ibs_matrix),
    ('spectral', SpectralGraphClustering, ibs_matrix),
]
```

`clusters.of('UPGMA', 3)` gives this table's column back. **The saved file** is grouped by cluster, one column per cluster listing its GBS ids:

```
clustering into 3 clusters
  k_means_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/k_means_clusters_k3.csv
  upgma_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/upgma_clusters_k3.csv
```

There is one file per K: `upgma_clusters_k2.csv` … `upgma_clusters_k10.csv`.

**Not included:** the tree itself and its heights. Only the cuts are kept; a dendrogram figure would need the full tree.

## 5. What comes with it

- **`ClusteringMethod`** (`relatedness/clustering/clustering_method.py`): the base class of k-means and UPGMA. It is a `Calculation` and a `SavableByCluster`, takes K in `__init__`, and gives `_numbered_by_size()`, moved out of `KMeansClustering`.
- **`Output.UPGMA_CLUSTERS`** = `upgma_clusters.csv`.
- **No new dependency:** `AgglomerativeClustering` is part of scikit-learn.
- **Tests** (`tests/relatedness/clustering/test_upgma_clustering.py`), on IBS made from varieties placed on a line:
  - similar varieties end up in the same cluster (1, 2, 3 / 8, 9, 10)
  - clusters are numbered from the largest
  - one more cluster splits one cluster in two
  - one row per variety and one column for K
  - the input is not changed
  - the file name is `upgma_clusters_k3.csv`
- **Tests** (`tests/relatedness/clustering/test_clustering_method.py`), on a method with fixed labels: it keeps its K, the largest cluster is 1, the same groups get the same numbers whatever the labels, and one row per variety and one column for K.
