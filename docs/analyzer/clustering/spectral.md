# Spectral clustering

What spectral clustering needs as input, what it does with it, and what it gives back.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [UPGMA](upgma.md) · **Next:** [silhouette](../evaluation/silhouette.md)

Spectral clustering treats the varieties as a **network**: every variety is a node, and every pair is joined by a link as strong as their IBS. It looks for the places where the network is **most weakly connected**, and cuts it there into K pieces. To find them, it gives each variety a few new coordinates from the eigenvectors of the network (its "spectrum", hence the name), and runs k-means on those.

## 1. What goes in

**The IBS matrix:** the table from [IBS similarity](../relatedness/ibs-similarity.md), one row and one column per variety:

```
        GBS001  GBS002  …
GBS id
GBS001  1.0000  0.9102  …
GBS002  0.9102  1.0000  …
… (126 × 126)
```

Spectral clustering needs a **similarity**: large for alike, small for different, never negative. IBS already is one, so unlike [UPGMA](upgma.md) there is no flip to `1 − IBS`: the IBS values are the link strengths as they are. Our values run from 0.5701 to 0.9910 between two varieties, so every pair is linked, and fairly strongly.

**The K values to try:** 2, 3, …, 10, from `CLUSTER_COUNTS`.

### The class

The code is `SpectralGraphClustering`, in `relatedness/clustering/spectral_graph_clustering.py`:

```python
class SpectralGraphClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.SPECTRAL_CLUSTERS.for_k(self.k)
```

- **`class SpectralGraphClustering(ClusteringMethod)`**: a clustering method, like k-means and UPGMA. From `ClusteringMethod` it gets `__init__(self, k)`, `get()`, a `save()` that writes the clusters grouped, and `_numbered_by_size()`. [k-means](k-means.md#the-class) shows the base class.
- **`output_file_name()`**: the file for this K, `spectral_clusters_k3.csv` for K = 3.

"Graph" is in the name because the varieties are clustered as a network (a graph), and because scikit-learn's own class, which does the work, is already called `SpectralClustering`.

## 2. What happens

1. **The network.** The links are the IBS values between two different varieties; a variety is not linked to itself. A variety's **degree** is the sum of its 125 links: how strongly it is connected overall.
2. **Normalize the links.** Each link is divided by $\sqrt{\text{degree}}$ of both its ends, so a variety that is strongly linked to everyone does not dominate.
3. **The graph Laplacian:** $L = I - (\text{normalized links})$. Its eigenvectors with the **smallest** eigenvalues describe the weakest places to cut the network.
4. **New coordinates.** Take those K eigenvectors: each gives every variety one number, so every variety gets **K coordinates**. Strongly linked varieties get almost the same coordinates.
5. **K-means** on the new coordinates, with 10 starts, the same as [k-means](k-means.md) but on K numbers per variety instead of 42,752.

Then the clusters are **numbered by size** with `_numbered_by_size()`, the same as every method.

### A tiny example

Four varieties, the same as UPGMA's example but as similarities (1 − distance):

|   | A | B | C | D |
|---|---|---|---|---|
| A | | **0.90** | 0.60 | 0.58 |
| B | 0.90 | | 0.62 | 0.60 |
| C | 0.60 | 0.62 | | **0.80** |
| D | 0.58 | 0.60 | 0.80 | |

**1. Degrees:** A = 0.90 + 0.60 + 0.58 = 2.08, B = 2.12, C = 2.02, D = 1.98.

**2. Normalized links:** each link divided by $\sqrt{\text{degree}}$ of both ends. A–B: $0.90 / \sqrt{2.08 \times 2.12} = 0.429$.

|   | A | B | C | D |
|---|---|---|---|---|
| A | | 0.429 | 0.293 | 0.286 |
| B | 0.429 | | 0.300 | 0.293 |
| C | 0.293 | 0.300 | | 0.400 |
| D | 0.286 | 0.293 | 0.400 | |

**3. Laplacian:** 1 on the diagonal, minus the normalized links elsewhere. Its eigenvalues are 0, 1.171, 1.400 and 1.429.

**4. New coordinates,** from the two eigenvectors with the smallest eigenvalues (K = 2):

| | 1st | 2nd |
|---|---|---|
| A | 0.349 | **−0.352** |
| B | 0.349 | **−0.330** |
| C | 0.349 | **+0.346** |
| D | 0.349 | **+0.370** |

The 1st coordinate is the same for every variety: the eigenvalue 0 always gives a constant, so it never separates anyone. The 2nd does the work: A and B are negative, C and D positive. Which side is negative does not matter: an eigenvector turned the other way round is still an eigenvector, so only the split counts.

**5. K-means** on these points finds {A, B} and {C, D}, the same as UPGMA's cut for K = 2.

### How it differs from k-means and UPGMA

- **It groups by connection, not by distance to a centre.** A chain of varieties, each close to the next, can be one cluster even if its two ends are far apart. K-means would cut such a chain in the middle.
- **It uses every link at once.** UPGMA decides one merge at a time and never undoes one; spectral clustering looks at the whole network together.
- **It is not nested.** Each K is a separate run, like k-means, so a variety can change group between K and K + 1.
- **It has randomness, from its k-means.** `random_state=0` fixes it, so every run gives the same clusters.

### `run()`, line by line

```python
def run(self, ibs_matrix: pd.DataFrame) -> Self:
    spectral = SpectralClustering(n_clusters=self.k, affinity='precomputed', random_state=0)
    labels = spectral.fit_predict(ibs_matrix)

    self._result = self._numbered_by_size(labels, ibs_matrix.index)

    return self
```

**1. `spectral = SpectralClustering(...)`** sets up scikit-learn's spectral clustering without running it.

- `n_clusters=self.k`: how many clusters to make, and also how many eigenvectors to take as new coordinates.
- `affinity='precomputed'`: the table given is **already the link strengths**. Without it, scikit-learn would treat each row as a point and make its own links from the distances between them (the default is a Gaussian kernel).
- `random_state=0`: fixes the starting points of the k-means at the end, and of the eigenvector search, so every run gives the same clusters.
- Not set, so scikit-learn's defaults: the normalized Laplacian, and k-means with 10 starts to assign the labels.

**2. `labels = spectral.fit_predict(ibs_matrix)`** runs steps 1 to 5 and gives one label per row, in the order of `ibs_matrix`. The diagonal (each variety's IBS with itself, 1) is ignored when the network is built.

**3. `self._result = self._numbered_by_size(labels, ibs_matrix.index)`** puts the `GBS id`s back next to the labels and numbers the clusters from the largest.

**4. `return self`**, so the chain can go on:

```python
SpectralGraphClustering(3).run(ibs_matrix).save().get()
```

`ibs_matrix` is only read, never changed.

## 3. The equations, with our numbers

**The links:** $W$, the IBS matrix with its diagonal set to 0:

$$
w_{xy} = IBS(x, y) \quad (x \ne y), \qquad w_{xx} = 0
$$

**The degree** of variety $x$, the sum of its links:

$$
d_x = \sum_{y} w_{xy}
$$

Every variety has 125 links of 0.57 to 0.99, so the degrees are close together: from **81.07** (15C427, GBS298) to **96.97** (Arapaho, GBS883), on average 91.68. NuMex Big Jim has 94.38 and Sandia 93.54. 15C427 is the least connected variety, and it is also one of the two that [UPGMA](upgma.md) splits off on their own at K = 4.

**The normalized Laplacian:**

$$
L = I - D^{-1/2} \, W \, D^{-1/2}, \qquad \text{so} \quad L_{xy} = -\frac{w_{xy}}{\sqrt{d_x \, d_y}} \quad (x \ne y), \qquad L_{xx} = 1
$$

For Big Jim and Sandia: $L_{xy} = -0.9102 / \sqrt{94.38 \times 93.54} = -0.0097$.

**The eigenvalues** of $L$, smallest first:

| | λ₁ | λ₂ | λ₃ | λ₄ | λ₅ | λ₆ | λ₇ | λ₈ |
|---|---|---|---|---|---|---|---|---|
| value | 0 | 0.9405 | 0.9442 | 0.9715 | 0.9980 | 1.0012 | 1.0033 | 1.0049 |

- λ₁ = 0 always, with a constant eigenvector: it separates nobody.
- An eigenvalue close to 0 would mean a cut through almost no links. Ours are all close to 1, because every pair of varieties shares at least 57% of its allele copies: there is no clean break in the network, only weaker and stronger parts.
- The gaps after λ₃ (0.0273) and after λ₄ (0.0265) are the largest after the first, which points to K = 3, with K = 4 close behind. This "eigengap" is only a hint; K is chosen by the [silhouette](../evaluation/silhouette.md) in a separate step.

**The new coordinates:** the first K eigenvectors $u_1, \ldots, u_K$, each divided by $\sqrt{d_x}$:

$$
y_x = \frac{1}{\sqrt{d_x}} \big(u_{1x}, u_{2x}, \ldots, u_{Kx}\big)
$$

At K = 3, every variety's 1st coordinate is 0.0093, the constant. The other two separate the clusters cleanly:

| Cluster | Varieties | 2nd coordinate | 3rd coordinate |
|---|---|---|---|
| 1 | 60 | −0.0097 to −0.0085 | −0.0026 to 0.0017 |
| 2 | 45 | 0.0089 to 0.0139 | −0.0082 to −0.0021 |
| 3 | 21 | 0.0044 to 0.0068 | 0.0188 to 0.0243 |

The 2nd coordinate puts cluster 1 on one side (negative) and the rest on the other; the 3rd lifts cluster 3 away from cluster 2. Big Jim is at (0.0093, 0.0095, −0.0069) and Sandia at (0.0093, 0.0097, −0.0071): almost the same point, both in cluster 2. K-means on these 126 points of 3 numbers gives the clusters.

**Why those are the clusters:** the average IBS of a link inside each cluster, and between two clusters:

| | cluster 1 (60) | cluster 2 (45) | cluster 3 (21) |
|---|---|---|---|
| cluster 1 (60) | 0.8355 | 0.7013 | 0.6531 |
| cluster 2 (45) | | 0.8128 | 0.6323 |
| cluster 3 (21) | | | 0.8479 |

Every cluster's own links (the diagonal) are stronger than its links to the other clusters. These are the same numbers as UPGMA's table, as 1 − IBS: there, 1 − 0.7013 = 0.2987.

### What the runs show

| K | Cluster sizes | Same as k-means? | Same as UPGMA? |
|---|---|---|---|
| 2 | 66, 60 | **yes**, same numbers | no (105, 21) |
| 3 | 60, 45, 21 | **yes**, same numbers | **yes**, same numbers |
| 4 | 60, 29, 21, 16 | no (60, 25, 21, 20) | no |
| 5 | 54, 34, 18, 10, 10 | no | no |
| 6 | 45, 28, 22, 11, 10, 10 | no | no |
| 7 | 37, 24, 22, 13, 10, 10, 10 | no | no |
| 8 | 23, 22, 20, 18, 14, 11, 10, 8 | no | no |
| 9 | 25, 21, 19, 16, 14, 11, 10, 8, 2 | no | no |
| 10 | 22, 21, 14, 13, 13, 12, 11, 10, 8, 2 | no | no |

- **K = 3:** all three methods find the same 60, 45 and 21 varieties, with the same numbers.
- **K = 2:** spectral and k-means both split 66 / 60; UPGMA splits off the 21 breeding lines.
- **K ≥ 4:** like k-means, spectral clustering splits large groups into groups of 10 or more. UPGMA splits off one or two distant varieties instead.

## 4. What comes out

**One table per K**, the same as every method: one row per variety, one column `K={k}`, 1 being the largest cluster.

```
        K=3
GBS id
GBS001  2
GBS002  2
…  (126 rows)
```

`Clustering` runs it with the IBS matrix, after k-means and UPGMA for the same K:

```python
methods = [
    ('k-means', KMeansClustering, genotypes),
    ('UPGMA', UpgmaClustering, ibs_matrix),
    ('spectral', SpectralGraphClustering, ibs_matrix),
]
```

`clusters.of('spectral', 3)` gives this table's column back. **The saved file** is grouped by cluster, one column per cluster listing its GBS ids:

```
clustering into 3 clusters
  …
  spectral_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/spectral_clusters_k3.csv
```

There is one file per K: `spectral_clusters_k2.csv` … `spectral_clusters_k10.csv`.

**Not included:** the eigenvalues and the new coordinates. Only the clusters are kept.

## 5. What comes with it

- **`Output.SPECTRAL_CLUSTERS`** = `spectral_clusters.csv`.
- **No new dependency:** `SpectralClustering` is part of scikit-learn.
- **Tests** (`tests/relatedness/clustering/test_spectral_graph_clustering.py`), on IBS made from varieties placed on a line:
  - similar varieties end up in the same cluster (1, 2, 3 / 8, 9, 10)
  - clusters are numbered from the largest
  - the same IBS always gives the same clusters
  - one row per variety and one column for K
  - the input is not changed
  - the file name is `spectral_clusters_k3.csv`
