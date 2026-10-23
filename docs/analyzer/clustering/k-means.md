# K-means clustering

What k-means needs as input, what it does with it, and what it gives back.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [IBS similarity](../relatedness/ibs-similarity.md) · **Next:** [UPGMA](upgma.md)

## 1. What goes in

**The preprocessed genotypes:** the table from [encode genotypes](../preprocessor/encode-genotypes.md). One row per SNP, one column per variety, every cell 2, 1 or 0:

```
rs#    alleles chrom pos  GBS001 GBS002 … (126 varieties)
SNP1   G/A     1     100  2      2
SNP2   C/T     1     200  1      2
…      (42,752 SNPs)
```

K-means does not use the IBS matrix, because it needs **coordinates** to work out the centre of a cluster (its average variety). IBS only says how similar two varieties are, so there is nothing to average. So the first step flips the table into **points**: one row per variety, with its 42,752 numbers as its coordinates.

```
         SNP1 SNP2 … SNP42752
GBS001   2    1    …
GBS002   2    2    …
… (126 varieties)
```

**The K values to try:** 2, 3, …, 10. They come from one shared setting, `CLUSTER_COUNTS`, so every clustering method uses the same values.

### The class

The code is `KMeansClustering`, in `relatedness/clustering/k_means_clustering.py`. Before `run()`:

```python
class KMeansClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.K_MEANS_CLUSTERS.for_k(self.k)
```

- **`class KMeansClustering(ClusteringMethod)`**: a clustering method. `ClusteringMethod`, in `relatedness/clustering/clustering_method.py`, is what every clustering method extends:

  ```python
  class ClusteringMethod(Calculation, SavableByCluster, ABC):
      def __init__(self, k: int):
          self.k = k
  ```

  - `Calculation` asks for `run()` and gives `get()`.
  - `SavableByCluster` asks for `output_file_name()` and gives a `save()` that writes the clusters grouped, one column per cluster.
  - `__init__(self, k)`: one object per K, so a method only takes K. `KMeansClustering(3)` makes 3 clusters; `Clustering` makes one for each K in `CLUSTER_COUNTS`.
  - It also gives `_numbered_by_size()`, which numbers the clusters from the largest (in section 2).
- **`output_file_name()`**: the file for this K, `k_means_clusters_k3.csv` for K = 3.

### The flip, line by line

The first line of `run()` makes the points:

```python
def run(self, genotypes: pd.DataFrame) -> Self:
    points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')
```

It is a chain of three steps, each working on the result of the one before. Here they are on a small table of 2 SNPs and 3 varieties:

```
   rs#   alleles chrom pos  GBS001 GBS002 GBS003
0  SNP1  G/A     1     100  2      2      0
1  SNP2  C/T     1     200  1      2      0
```

**1. `genotypes.drop(columns=list(SNP_COLUMNS))`** removes the four columns that describe the SNP (`rs#`, `alleles`, `chrom`, `pos`). They are names and positions, not genotypes, and k-means can only work with the 2/1/0 numbers.

```
   GBS001 GBS002 GBS003
0  2      2      0
1  1      2      0
```

- `SNP_COLUMNS` is a tuple, and pandas reads a tuple given to `drop` as the name of *one* column. `list()` makes it drop the four.
- `drop` returns a new table, so `genotypes` itself is not changed.

**2. `.T`** transposes the table: rows become columns and columns become rows.

```
        0  1
GBS001  2  1
GBS002  2  2
GBS003  0  0
```

K-means groups **rows**, and treats each row as one point. Before the flip each row was a SNP, so it would have grouped SNPs. After it, each row is a variety and its genotypes are its coordinates. The columns are now the old row numbers (0, 1, …); their names do not matter, only the values are used.

**3. `.rename_axis('GBS id')`** names the row labels. After the flip they are GBS001, GBS002, … but the index has no name.

```
        0  1
GBS id
GBS001  2  1
GBS002  2  2
GBS003  0  0
```

The result reuses this index, so the saved CSV's first column is headed `GBS id`, the same as in `ibs_similarity.csv`.

`points` now has one row per variety, labelled by `GBS id`, with that variety's genotypes as numbers. On the real data that is 126 rows × 42,752 columns, and it goes straight to `KMeans(...).fit_predict(points)`.

## 2. What happens

For each K, the steps of Lesson 2:

1. **Start:** pick K varieties as the first cluster centres, with k-means++ (Lesson 3, slide 41): the first at random, then each next one at random but with far-away varieties more likely, so the starting centres are spread out.
2. **Assign:** put every variety in the cluster whose centre is **nearest**, by straight-line (Euclidean) distance over all 42,752 numbers.
3. **Update:** move each centre to the **average** of the varieties in its cluster.
4. **Repeat** steps 2 and 3 until no variety changes cluster.

Two extra details:

- **10 different starts** (Lesson 3): a bad start can get stuck in a poor answer, so k-means runs 10 times and keeps the run with the lowest SSE, which means the tightest clusters. The random seed is fixed, so everyone gets the same result every time.
- **Numbered by size:** the labels k-means gives are arbitrary. The same group could be "0" in one run and "2" in another. So the clusters are renumbered **1 = largest, 2 = next, …**, by `_numbered_by_size()`, which every clustering method gets from `ClusteringMethod`. That way "cluster 1" means the same thing across K values and across methods.

### A tiny example

Suppose there is only one SNP, so each variety is a single number. Six varieties sit at 1, 2, 3, 8, 9 and 10, and K = 2:

| Round | Centres | Clusters |
|---|---|---|
| Start | 1 and 2 | |
| 1 | 1 and 2 | {1} and {2, 3, 8, 9, 10} |
| 2 | 1 and 6.4 (the averages from round 1) | {1, 2, 3} and {8, 9, 10} |
| 3 | 2 and 9 (the averages from round 2) | {1, 2, 3} and {8, 9, 10}, no change, so it stops |

The real run does exactly this, with 42,752 numbers per variety instead of one.

### The rest of `run()`, line by line

After the flip (section 1), `run()` clusters the points and numbers the clusters by size:

```python
labels = KMeans(n_clusters=self.k, n_init=10, random_state=0).fit_predict(points)

self._result = self._numbered_by_size(labels, points.index)

return self
```

Here is each line on 5 varieties with K = 2, starting from these points:

```
        0  1  …
GBS id
GBS001  2  1  …
GBS002  0  0  …
GBS003  0  1  …
GBS004  2  2  …
GBS005  0  0  …
```

**1. `labels = KMeans(n_clusters=self.k, n_init=10, random_state=0).fit_predict(points)`** runs k-means itself, with scikit-learn's `KMeans`.

- `KMeans(...)` sets up the method without running it:
  - `n_clusters=self.k`: how many clusters to make (here 2).
  - `n_init=10`: the 10 different starts; the run with the lowest SSE is kept.
  - `random_state=0`: the fixed seed, so every run on every computer gives the same clusters.
  - The start method is not set, so scikit-learn's default is used: k-means++.
- `.fit_predict(points)` does two things in one call. `fit` runs start, assign, update and repeat until no variety changes cluster. `predict` says which cluster each row ended up in.

It returns a plain array of numbers, one per row, in the same order as `points`:

```
[1, 0, 0, 1, 0]
```

There are no variety names in it; the first number belongs to GBS001, and so on. The numbers start at 0 and are arbitrary: "0" only means "the cluster k-means happened to find first".

**2. `self._result = self._numbered_by_size(labels, points.index)`** renumbers the clusters by size and makes the result. `points.index` holds the `GBS id`s, in the same order as the array. `self._result = …` stores the result on the object, where `get()` hands it back later.

`_numbered_by_size()` is in `ClusteringMethod`, so every clustering method numbers its clusters the same way. It uses the method's own K, so only the labels and the varieties are passed:

```python
def _numbered_by_size(self, labels: np.ndarray, varieties: pd.Index) -> pd.DataFrame:
    clusters = pd.Series(labels, index=varieties)

    largest_first = clusters.value_counts().index
    number_by_size = {label: number for number, label in enumerate(largest_first, start=1)}

    return clusters.map(number_by_size).to_frame(f'K={self.k}')
```

Line by line, with the labels above:

**a. `clusters = pd.Series(labels, index=varieties)`** puts the variety names back next to the numbers.

```
GBS id
GBS001    1
GBS002    0
GBS003    0
GBS004    1
GBS005    0
```

**b. `largest_first = clusters.value_counts().index`** finds the order of the clusters by size. `value_counts()` counts the varieties in each cluster, most first:

```
0    3
1    2
```

`.index` keeps only the cluster labels in that order, so `largest_first` is `[0, 1]`. If two clusters have the same size, pandas still puts one first; either order is fine, since it is only a label.

**c. `number_by_size = {label: number for number, label in enumerate(largest_first, start=1)}`** builds a lookup from k-means' label to our number. `enumerate(largest_first, start=1)` walks through `[0, 1]` counting from 1, giving the pairs `(1, 0)` and `(2, 1)`, and the `{label: number …}` part turns them into:

```
{0: 1, 1: 2}
```

So k-means' cluster 0 (the largest) becomes cluster 1, and its cluster 1 becomes cluster 2.

**d. `return clusters.map(number_by_size).to_frame(f'K={self.k}')`** makes the result.

- `.map(number_by_size)` replaces each label with its number from the lookup.
- `.to_frame(f'K={self.k}')` turns that list into a one-column table named `K=2`, keeping the `GBS id` index.

```
        K=2
GBS id
GBS001  2
GBS002  1
GBS003  1
GBS004  2
GBS005  1
```

**3. `return self`** returns the object itself, not the table, so the next call can follow in the chain:

```python
KMeansClustering(2).run(genotypes).save().get()
```

`save()` writes the result to `k_means_clusters_k2.csv`, and `get()` returns it.

## 3. The equations, with our numbers

The notation of Lesson 2 (slide 22). The numbers are from the real run at **K = 3**, which gives clusters of **60, 45 and 21** varieties: cluster 1 holds the paprika, cayenne, pimiento and NMCA lines, cluster 2 the NuMex green chiles and jalapeños, cluster 3 the 20C breeding lines.

**The setup.** Each variety is a point $x$ with one coordinate per SNP, each 2, 1 or 0. There are $d = 42{,}752$ SNPs ($d$ for the number of attributes, as in Lesson 2's complexity O(n·K·I·d)):

$$
x = (x_1, x_2, \ldots, x_{42752})
$$

For example, the first five SNPs of two varieties:

$$
\text{NuMex Big Jim (GBS001)} = (2, 1, 1, 1, 2, \ldots) \qquad \text{Sandia (GBS002)} = (2, 2, 2, 2, 2, \ldots)
$$

There are $K = 3$ clusters $C_1, C_2, C_3$, each with a centre (centroid) $m_1, m_2, m_3$.

### Distance: how far a variety is from a centre

The straight-line (Euclidean) distance, over every SNP $j$, where $m_{ij}$ is centre $i$'s value at SNP $j$:

$$
dist(x, m_i) = \sqrt{\sum_{j=1}^{42752} (x_j - m_{ij})^2}
$$

The same formula works between two varieties. Big Jim and Sandia, SNP by SNP:

| Genotypes differ by | SNPs | Each adds $(x_j - y_j)^2$ | Total |
|---|---|---|---|
| 0 (same) | 37,569 | 0 | 0 |
| 1 (e.g. 2 vs 1) | 2,692 | 1 | 2,692 |
| 2 (2 vs 0) | 2,491 | 4 | 9,964 |
| **all** | **42,752** | | **12,656** |

$$
dist(\text{Big Jim}, \text{Sandia}) = \sqrt{12{,}656} \approx 112.5
$$

These are the same differences IBS counts: $IBS = 1 - (2{,}692 + 2 \times 2{,}491) / (2 \times 42{,}752) = 0.9102$, the value in `ibs_similarity.csv`. IBS adds the differences; Euclidean distance squares them first, so a 2 vs 0 counts four times a 2 vs 1.

### Assign: each variety joins its nearest centre

$$
x \in C_i \quad \text{where} \quad i = \arg\min_{k} \; dist(x, m_k)
$$

Big Jim's distance to each of the three final centres:

$$
dist(\text{Big Jim}, m_1) = 176.4 \qquad dist(\text{Big Jim}, m_2) = \mathbf{101.6} \qquad dist(\text{Big Jim}, m_3) = 211.7
$$

The smallest is $m_2$, so Big Jim is in **cluster 2**. Sandia, at 178.6, 104.0 and 214.0, is too.

### Update: each centre moves to the average of its cluster

$$
m_i = \frac{1}{|C_i|} \sum_{x \in C_i} x
$$

$|C_i|$ is the number of varieties in cluster $i$. The average is taken SNP by SNP. At the first SNP (`SCM002812.1_12419`):

| Cluster | $\lvert C_i \rvert$ | Genotypes at the first SNP | Sum | Centre $m_{i1}$ |
|---|---|---|---|---|
| 1 | 60 | 59 × 2, 1 × 0 | 118 | 118 / 60 = **1.967** |
| 2 | 45 | 38 × 2, 3 × 1, 4 × 0 | 79 | 79 / 45 = **1.756** |
| 3 | 21 | 21 × 2 | 42 | 42 / 21 = **2.000** |

So a centre has coordinates such as 1.967 or 1.756, not only 2, 1 or 0. It is an "average variety", not a real one.

### SSE: the score k-means makes as small as it can

$$
SSE = \sum_{i=1}^{K} \sum_{x \in C_i} dist^2(m_i, x)
$$

In words: for each variety, take its distance to its own centre, square it, and add these up over all varieties. **Small SSE = tight clusters.** At K = 3, cluster by cluster:

$$
SSE = \underbrace{761{,}884}_{C_1,\ 60\ \text{varieties}} + \underbrace{646{,}275}_{C_2,\ 45} + \underbrace{242{,}025}_{C_3,\ 21} = 1{,}650{,}184
$$

Big Jim alone adds $101.6^2 \approx 10{,}316$ to cluster 2's share.

**The assign and update steps each lower the SSE, or leave it the same.** Joining the nearest centre can only shrink distances, and the average is the point with the smallest squared distance to its group. That is why k-means always stops. Three plain random starts at K = 3, round by round:

| Start | SSE after each round | Ends with |
|---|---|---|
| A | 3,970,714 → 2,195,593 → 2,150,467 → 2,090,662 → 1,938,001 → 1,702,058 → **1,650,184** | 60 / 45 / 21 |
| B | 3,842,430 → 2,069,627 → 2,031,433 → 1,952,021 → 1,849,096 → **1,650,184** | 60 / 45 / 21 |
| C | 3,698,348 → 2,014,881 → 2,002,951 → **2,002,076** | 65 / 40 / 21: stuck |

**The 10 starts** are there for start C: it stops at a worse answer (higher SSE). Comparing the starts by SSE, **the lowest wins**, so C would lose to A or B. With k-means++ starts, all 10 reach 1,650,184 here.

**SSE cannot choose K.** More clusters always means tighter clusters, so the SSE keeps falling as K grows:

| K | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| SSE (thousands) | 2,144 | 1,650 | 1,537 | 1,440 | 1,333 | 1,290 | 1,237 | 1,208 | 1,153 |

That is why K is judged by the [silhouette](../evaluation/silhouette.md), in a separate step.

### The tiny example, with the equations

Six varieties at 1, 2, 3, 8, 9 and 10, K = 2, starting centres 1 and 2:

| Round | Clusters (assign) | Centres (update) | SSE |
|---|---|---|---|
| 1 | {1} and {2, 3, 8, 9, 10} | 1 and 6.4 | 0 + (4.4² + 3.4² + 1.6² + 2.6² + 3.6²) = **53.2** |
| 2 | {1, 2, 3} and {8, 9, 10} | 2 and 9 | (1² + 0² + 1²) + (1² + 0² + 1²) = **4** |
| 3 | no change, so it stops | | **4** |

The SSE falls from 53.2 to 4: each round makes the clusters tighter.

**Not an equation:** numbering the clusters by size (1 = largest) only relabels them. It does not change which varieties are together, so it does not change the SSE.

## 4. What comes out

**One table per K:** one row per variety, one column `K={k}`, each cell that variety's cluster number, 1 being the largest cluster. At K = 3 the clusters have 60, 45 and 21 varieties, and GBS001 and GBS002 are both in cluster 2:

```
        K=3
GBS id
GBS001  2
GBS002  2
…  (126 rows)
```

`Clustering` runs every clustering method for each K in `CLUSTER_COUNTS`, K in the outer loop, so all methods are run for the same K together:

```python
methods = [
    ('k-means', KMeansClustering, genotypes),
    ('UPGMA', UpgmaClustering, ibs_matrix),
    ('spectral', SpectralGraphClustering, ibs_matrix),
]

clusters = Clusters()
for k in CLUSTER_COUNTS:
    typer.echo(f'clustering into {k} clusters')
    for name, method, data in methods:
        clusters.add(name, k, method(k).run(data).save().get())
```

`run()` clusters, `save()` writes the file, and `get()` hands the table to `clusters`, where `clusters.of('k-means', 3)` gives it back as a column.

**The saved file is grouped by cluster**, for people to read: `k_means_clusters_k3.csv` has one column per cluster, each listing the GBS ids in it. Clusters have different sizes, so the shorter columns end with empty cells:

```
1,2,3
GBS641,GBS001,GBS022
GBS642,GBS002,GBS324
…  (60 rows: the largest cluster)
```

`KMeansClustering` gets this from `SavableByCluster`, through `ClusteringMethod`, whose `save()` writes the grouped view instead of `get()`. `get()` still gives one row per variety, which is what every later step needs.

```
clustering into 3 clusters
  k_means_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/k_means_clusters_k3.csv
```

There is one file per K: `k_means_clusters_k2.csv` … `k_means_clusters_k10.csv`.

**Not included:** the **silhouette score**. [Scoring](../evaluation/silhouette.md) is a separate step, so that every method is judged with the same ruler (1 − IBS). K-means only produces the clusters.

## 5. What comes with it

- **`relatedness/clustering/cluster_counts.py`:** `CLUSTER_COUNTS = range(2, 11)`. It starts at 2 because the silhouette needs at least two clusters, and stops at 10 as the group planned.
- **`scikit-learn`** as a dependency, for its `KMeans`. It stops with a clear error if K is larger than the number of varieties, so there is no guard of our own.
- **`Output.K_MEANS_CLUSTERS`** = `k_means_clusters.csv`, and `Output.for_k(k)` for the file of one K.
- **`SavableByCluster`** (`datasets/savable_by_cluster.py`): saves the grouped view.
- **`ClusteringMethod`** (`relatedness/clustering/clustering_method.py`): the base of every clustering method, shared with [UPGMA](upgma.md). It takes K and numbers the clusters from the largest.
- **Tests** (`tests/relatedness/clustering/test_k_means_clustering.py`):
  - close varieties end up in the same cluster (1, 2, 3 / 8, 9, 10)
  - clusters are numbered from the largest
  - one row per variety and one column for K
  - the input is not changed
  - the file name is `k_means_clusters_k3.csv`
