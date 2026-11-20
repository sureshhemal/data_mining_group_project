# How `analyze` works

`uv run chile-pepper analyze` runs the analysis on the converted CSV files. It calls each step below in order, and each step takes what the one before it returns. Steps save their results to `PROCESSED_DATA_DIR`, but nothing is read back: the results are passed on in memory.

This page is the map. Each step has its own page, in the same layout: what goes in, what happens (with our numbers), the code line by line, and what comes out. Each page links to the step before and after it, so they can be read in order from [loading](load/loading.md).

## The flow

```
Analyze().run()                                      cli/commands/analyze.py
 │
 ├─ 1. Load            DatasetLoader().load_all()
 │                       → phenotypes, genotypes (as text)
 │
 ├─ 2. Preprocessing   Preprocessing().run(genotypes)
 │     ├─ drop unused columns
 │     ├─ categorize genotypes
 │     ├─ drop unusable SNPs
 │     └─ encode genotypes
 │                       → genotypes as 2, 1 or 0
 │
 ├─ 3. Relatedness     Relatedness().run(genotypes)
 │     └─ IBS similarity
 │                       → ibs_matrix
 │
 ├─ 4. PCA             Pca().run(genotypes)
 │     └─ coordinates and explained variance, saved for the charts
 │                       → PCA coordinates
 │
 ├─ 5. Clustering      Clustering().run(genotypes, ibs_matrix)
 │     └─ for K = 2 … 10: k-means, UPGMA, spectral
 │                       → clusters (a Clusters)
 │
 ├─ 6. Evaluation      Evaluation().run(ibs_matrix, clusters)
 │     └─ silhouette score of every method and K
 │                       → silhouette scores, K × method
 │
 └─ 7. Anomaly         AnomalyDetection().run(genotypes, ibs_matrix,
       detection         pca_coordinates, clusters)
       ├─ scores: centroid distance, k-NN distance, LOF, Isolation Forest
       ├─ consensus: each method's top n, counted as votes
       └─ checks: stability, silhouette with and without the anomalies
                         → the consensus, one row per variety
```

```python
datasets = self._load()

genotypes = Preprocessing().run(datasets.genotypes)
ibs_matrix = Relatedness().run(genotypes)
pca_coordinates = Pca().run(genotypes)
clusters = Clustering().run(genotypes, ibs_matrix)
Evaluation().run(ibs_matrix, clusters)
AnomalyDetection().run(genotypes, ibs_matrix, pca_coordinates, clusters)
```

| # | Step | Code | Saves | Page |
|---|---|---|---|---|
| 1 | Load | `datasets/loader.py` | | [loading](load/loading.md) |
| 2.1 | Drop unused columns | `preprocessor/steps/drop_unused_columns.py` | | [drop unused columns](preprocessor/drop-unused-columns.md) |
| 2.2 | Categorize genotypes | `preprocessor/steps/categorize_genotypes.py` | | [categorize genotypes](preprocessor/categorize-genotypes.md) |
| 2.3 | Drop unusable SNPs | `preprocessor/steps/drop_unusable_snps.py` | | [drop unusable SNPs](preprocessor/drop-unusable-snps.md) |
| 2.4 | Encode genotypes | `preprocessor/steps/encode_genotypes.py` | `preprocessed_genotypes.csv` | [encode genotypes](preprocessor/encode-genotypes.md) |
| 3 | IBS similarity | `relatedness/ibs_similarity.py` | `ibs_similarity.csv` | [IBS similarity](relatedness/ibs-similarity.md) |
| 4 | PCA | `relatedness/pca/` | `pca_coordinates.csv`, `pca_explained_variance.csv` | [PCA](relatedness/pca.md) |
| 5.1 | k-means | `relatedness/clustering/k_means_clustering.py` | `k_means_clusters_k2.csv` … `_k10.csv` | [k-means](clustering/k-means.md) |
| 5.2 | UPGMA | `relatedness/clustering/upgma_clustering.py` | `upgma_clusters_k2.csv` … `_k10.csv` | [UPGMA](clustering/upgma.md) |
| 5.3 | spectral | `relatedness/clustering/spectral_graph_clustering.py` | `spectral_clusters_k2.csv` … `_k10.csv` | [spectral](clustering/spectral.md) |
| 6 | Silhouette scores | `relatedness/clustering/silhouette_scores.py` | `silhouette_scores.csv` | [silhouette](evaluation/silhouette.md) |
| 7.1 | Relative centroid distance | `anomaly/relative_centroid_distance.py` | | [centroid distance](anomaly/centroid-distance.md) |
| 7.2 | k-NN distance | `anomaly/knn_distance.py` | | [k-NN distance](anomaly/knn-distance.md) |
| 7.3 | LOF | `anomaly/local_outlier_factor.py` | | [LOF](anomaly/local-outlier-factor.md) |
| 7.4 | Isolation Forest | `anomaly/isolation_forest.py` | | [Isolation Forest](anomaly/isolation-forest.md) |
| 7.5 | Scores and consensus | `anomaly/anomaly_scores.py`, `anomaly/anomaly_consensus.py` | `anomaly_scores.csv`, `anomaly_consensus.csv` | [consensus](anomaly/consensus.md) |
| 7.6 | Checks | `anomaly/anomaly_stability.py`, `anomaly/anomaly_silhouette.py` | `anomaly_stability.csv`, `anomaly_silhouette.csv` | [checks](anomaly/checks.md) |

## 1. Load

Reads `phenotypes.csv` and `genotypes.csv`, the copies of the workbook's sheets made by `convert`, every value as text. If they are missing, `analyze` stops and says to run `convert` first.

→ [loading](load/loading.md)

## 2. Preprocessing

`Preprocessing` runs `GenotypePreprocessor`, which passes the genotypes through four steps, then saves the result as `preprocessed_genotypes.csv`. 44,736 SNPs become 42,752, each genotype the copies of the common letter (2, 1 or 0).

1. [drop unused columns](preprocessor/drop-unused-columns.md): 7 columns that are the same in every row
2. [categorize genotypes](preprocessor/categorize-genotypes.md): both common, mixed, both rare, missing or invalid
3. [drop unusable SNPs](preprocessor/drop-unusable-snps.md): every SNP with a missing or invalid genotype
4. [encode genotypes](preprocessor/encode-genotypes.md): both common 2, mixed 1, both rare 0

## 3. Relatedness

Objective 1: how genetically similar the varieties are. For now it has one calculation, run as `IbsSimilarity().run(genotypes).save().get()`.

- [IBS similarity](relatedness/ibs-similarity.md): for every pair of varieties, the share of allele copies they have in common, from 0 to 1. A 126 × 126 matrix, saved as `ibs_similarity.csv`.

## 4. PCA

`Pca` runs `PcaCoordinates` and `PcaExplainedVariance` on the preprocessed genotypes and saves both, for the charts. It returns the coordinates, but nothing later in `analyze` uses them.

- [PCA](relatedness/pca.md): the directions in which the varieties differ most, and each variety's position along the first 10. PC1 and PC2 keep 39.1% of the variation and separate the three K = 3 clusters. Saved as `pca_coordinates.csv` and `pca_explained_variance.csv`.

## 5. Clustering

Groups the varieties into clusters of related ones. `Clustering` runs every clustering method for each K in `CLUSTER_COUNTS` (2 … 10). K is the outer loop, so all methods run for the same K together:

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

return clusters
```

- **Adding a method** is one more line in `methods`: a class that extends `ClusteringMethod` and names its file with `Output.….for_k(self.k)`.
- **The result** is a `Clusters`, holding every method's clusters for every K (below).
- **The cluster numbers** come from `ClusteringMethod._numbered_by_size()`, shared by every method: 1 is the largest cluster, 2 the next, and so on. The labels a method gives are arbitrary, so this is what makes the same group get the same number in every method's file. At K = 3, k-means, UPGMA and spectral clustering find the same three groups, numbered 1, 2 and 3 in all three.
- **The saved files** are one per method and K, grouped by cluster: one column per cluster, listing the GBS ids in it.

Methods:

- [k-means](clustering/k-means.md): on the genotypes as coordinates. Saves `k_means_clusters_k2.csv` … `k_means_clusters_k10.csv`.
- [UPGMA](clustering/upgma.md): hierarchical clustering with average linkage, on the distances 1 − IBS. Saves `upgma_clusters_k2.csv` … `upgma_clusters_k10.csv`.
- [spectral](clustering/spectral.md): the varieties as a network linked by IBS, cut where the links are weakest. Saves `spectral_clusters_k2.csv` … `spectral_clusters_k10.csv`.

### Clusters: every method's clusters in one place

`Clustering().run()` returns a `Clusters` (`relatedness/clustering/clusters.py`). It keeps each method's clusters for each K, added with `clusters.add(method, k, table)`, and answers the questions a later step, or a developer, asks of them:

| Query | Gives | Example on our data |
|---|---|---|
| `clusters.of('UPGMA', 3)` | each variety's cluster number, labelled by `GBS id` | GBS001 → 2, GBS002 → 2, … (126 rows) |
| `clusters.members('UPGMA', 4, 4)` | the GBS ids in one cluster | `['GBS296', 'GBS298']`, the two varieties UPGMA splits off at K = 4 |
| `clusters.of_variety('GBS001')` | one variety's cluster for every K and method | a table, below |
| `clusters.methods` | the methods, in the order they were run | `['k-means', 'UPGMA', 'spectral']` |
| `clusters.ks` | the K values | `[2, 3, …, 10]` |

Where NuMex Big Jim goes:

```
   k-means  UPGMA  spectral
K
2        1      1         1
3        2      2         2
4        4      2         4
5        3      2         2
…
```

The numbers are each method's own, from the largest cluster down: at K = 4, Big Jim's group is k-means' 4th largest but UPGMA's 2nd.

```python
class Clusters:
    def __init__(self):
        self._by_method_and_k: dict[tuple[str, int], Series] = {}

    def add(self, method: str, k: int, clusters: DataFrame) -> None:
        self._by_method_and_k[method, k] = clusters[f'K={k}']

    def of(self, method: str, k: int) -> Series:
        return self._by_method_and_k[method, k]
```

- **`_by_method_and_k`**: one entry per method and K, `('UPGMA', 3)` → that column of cluster numbers. It is private: every use goes through the queries, so how it is stored can change without changing them.
- **`add()`** keeps the `K={k}` column of the table a method returns.
- **`members()`** picks the GBS ids whose number is the cluster asked for; **`of_variety()`** reads one variety from every `of(method, k)`; **`methods`** and **`ks`** list the keys, each once, in the order they were added.

## 6. Evaluation

Scores the clusters, so that K can be chosen. `Evaluation` runs `SilhouetteScores().run(ibs_matrix, clusters).save().get()`: for every method and K, the average silhouette on the distances 1 − IBS, from −1 to 1, higher meaning better separated clusters.

- [silhouette](evaluation/silhouette.md): saves `silhouette_scores.csv`, 9 rows (K) × 3 columns (methods). **K = 3 scores best for every method**, at 0.4422.

## 7. Anomaly detection

Objective 2: which varieties are genetically distinct, and are they the ones that look apart from their cluster in the PCA plot? `AnomalyDetection`, in `cli/pipeline/anomaly_detection.py`, lists the methods with the data each one runs on, like `Clustering`:

```python
class AnomalyDetection:
    def run(
        self, genotypes: DataFrame, ibs_matrix: DataFrame, pca_coordinates: DataFrame, clusters: Clusters
    ) -> DataFrame:
        labels = clusters.of('UPGMA', 3)
        distances = 1 - ibs_matrix

        detectors = [
            (AnomalyMethod.CENTROID_DISTANCE, RelativeCentroidDistance(labels), pca_coordinates),
            (AnomalyMethod.KNN_DISTANCE, KnnDistance(neighbors=5), distances),
            (AnomalyMethod.LOF_5_NEIGHBORS, LocalOutlierFactor(neighbors=5), distances),
            (AnomalyMethod.LOF_10_NEIGHBORS, LocalOutlierFactor(neighbors=10), distances),
            (AnomalyMethod.ISOLATION_FOREST, IsolationForest(), genotypes),
        ]

        typer.echo('scoring the varieties for anomalies')
        scores_by_method = {method: self._timed(method, detector, data) for method, detector, data in detectors}
        scores = AnomalyScores().run(scores_by_method).save().get()

        typer.echo('counting the votes for each variety')
        consensus = AnomalyConsensus().run(scores, ibs_matrix).save().get()

        typer.echo('checking the anomalies')
        AnomalyStability().run(scores, ibs_matrix, genotypes).save()
        AnomalySilhouette().run(ibs_matrix, labels, consensus).save()

        return consensus
```

- **The clusters** are K = 3, the best K for every method. At K = 3 all three methods find the same groups, so the UPGMA labels stand for all of them. `AnomalyDetection` reads them from `Clusters` and passes a plain Series on, so `anomaly/` never imports `relatedness/` (design rule 3).
- **`neighbors`**, not `k`: in this project `k` is always the number of clusters.
- **An anomaly is unusual, not misplaced.** A flagged variety can still be closest to its own cluster, only far from even its nearest relatives. Whether a variety sits in the wrong cluster is a different question, and it is not part of this step.
- **No quota per cluster.** Each method ranks all 126 varieties together, so a cluster can have no anomalies, or several. Only the centroid distance uses the clusters at all.

### The scores

Each method gives every variety one score, labelled by `GBS id`: the higher, the more unusual. Each extends `AnomalyDetector`.

| Method | Asks | Runs on | Score |
|---|---|---|---|
| [relative centroid distance](anomaly/centroid-distance.md) | Is it far from the centre of its own cluster? | the 10 PCA coordinates | its distance to its cluster's centroid ÷ the cluster's median distance; 1 is typical |
| [k-NN distance](anomaly/knn-distance.md) | Are even its closest relatives far away? | 1 − IBS | the distance to its 5th nearest neighbor |
| [LOF](anomaly/local-outlier-factor.md) | Is its neighborhood sparser than its neighbors' neighborhoods? | 1 − IBS | the neighbors' average density ÷ its own; about 1 is normal |
| [Isolation Forest](anomaly/isolation-forest.md) | Do random cuts on single SNPs separate it quickly? | the genotypes, one row per variety | 0 to 1, from the average path length over 100 trees; near 1 is an anomaly |

Distances and densities say less in high dimensions, so the first three run on the PCA coordinates or 1 − IBS. Isolation Forest never measures a distance, so it takes all 42,752 SNPs. LOF runs twice: with 5 neighbors a distinct pair hides each other (masking), with 10 it shows.

### The consensus

→ [consensus](anomaly/consensus.md)

The scores are on different scales, so each method flags its **top 6** (about 5%) instead of using a threshold. Each flag is a vote, from the four `VOTERS`: LOF votes with 10 neighbors only. 4 votes is **strong**, 2–3 **moderate**, 1 **weak**, 0 **normal**.

On our data: **15C427 strong, 15C425 and Machete moderate**, 14 weak, 109 normal.

### The checks

→ [checks](anomaly/checks.md)

There are no labels, so precision, recall and ROC curves can't be used. Instead:

- **Stability:** the votes again with the top 10, with LOF at 5 neighbors, and with four other Isolation Forest seeds. The three anomalies keep at least 2 votes under every change.
- **Silhouette with and without the anomalies:** 0.4422 with all 126 varieties, 0.4479 without the three.

They run inside step 7, not in `Evaluation`, because they need the consensus.

The charts and tables are in `notebooks/04_anomalies.ipynb`: each method's scores sorted, who each method flags, the PCA map with the anomalies marked, LOF with 5 and 10 neighbors, how much the methods agree, and the stability of the votes.

## What it prints

```
loading
  phenotypes.csv      126 rows × 5 columns
  genotypes.csv     44736 rows × 137 columns
preprocessing genotypes
  preprocessed_genotypes.csv  42752 rows × 130 columns
  saved to <PROCESSED_DATA_DIR>/preprocessed_genotypes.csv
calculating IBS similarity
  ibs_similarity.csv    126 rows × 126 columns
  saved to <PROCESSED_DATA_DIR>/ibs_similarity.csv
calculating principal components
  pca_coordinates.csv    126 rows × 10 columns
  saved to <PROCESSED_DATA_DIR>/pca_coordinates.csv
  pca_explained_variance.csv     10 rows × 1 columns
  saved to <PROCESSED_DATA_DIR>/pca_explained_variance.csv
clustering into 2 clusters
  k_means_clusters_k2.csv     66 rows × 2 columns
  saved to <PROCESSED_DATA_DIR>/k_means_clusters_k2.csv
  upgma_clusters_k2.csv    105 rows × 2 columns
  saved to <PROCESSED_DATA_DIR>/upgma_clusters_k2.csv
  spectral_clusters_k2.csv     66 rows × 2 columns
  saved to <PROCESSED_DATA_DIR>/spectral_clusters_k2.csv
clustering into 3 clusters
  k_means_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/k_means_clusters_k3.csv
  upgma_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/upgma_clusters_k3.csv
  spectral_clusters_k3.csv     60 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/spectral_clusters_k3.csv
…
clustering into 10 clusters
  k_means_clusters_k10.csv     29 rows × 10 columns
  saved to <PROCESSED_DATA_DIR>/k_means_clusters_k10.csv
  upgma_clusters_k10.csv     57 rows × 10 columns
  saved to <PROCESSED_DATA_DIR>/upgma_clusters_k10.csv
  spectral_clusters_k10.csv     22 rows × 10 columns
  saved to <PROCESSED_DATA_DIR>/spectral_clusters_k10.csv
scoring the clusters by silhouette
  silhouette_scores.csv      9 rows × 3 columns
  saved to <PROCESSED_DATA_DIR>/silhouette_scores.csv
scoring the varieties for anomalies
  centroid distance         2.5 ms
  k-NN distance             0.3 ms
  LOF (5 neighbors)         0.8 ms
  LOF (10 neighbors)        0.5 ms
  isolation forest        212.3 ms
  anomaly_scores.csv    126 rows × 5 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_scores.csv
counting the votes for each variety
  anomaly_consensus.csv    126 rows × 8 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_consensus.csv
checking the anomalies
  anomaly_stability.csv    126 rows × 7 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_stability.csv
  anomaly_silhouette.csv      2 rows × 2 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_silhouette.csv
```

The times change from run to run; they are printed, not saved.

For a grouped clusters file, "rows" is the size of the largest cluster and "columns" is K.

All files are replaced on every run.

## Design rules

These hold everywhere; new code should follow them.

1. **Paths come from `config`, not from arguments.** `CsvWriter` and `DatasetLoader` use `config.PROCESSED_DATA_DIR`, and `cli/settings.py` checks `config.RAW_DATA_FILE`. Read a setting as `config.X` when it is needed, never `from chile_pepper.config import X`: the tests point every setting at a temporary folder by reloading `config`, which a copied value would miss.
2. **Nothing changes what it is given.** Steps and calculations return new values; no input is modified. Every step and calculation has a "the table it is given is not changed" test.
3. **Stages never import each other.** `parser/`, `preprocessor/`, `relatedness/` and `anomaly/` share only `datasets/` and `calculation.py`. `cli/` is what connects them.
4. **Calculating and saving are separate.**
   - A calculation extends `Calculation`: `run()` keeps the result in `self._result` and returns `self`, and `get()` returns the result.
   - A calculation whose result is saved also lists `Savable`, after `Calculation`, and names its file in `output_file_name()`. `save()` writes `get()` to that file and returns `self`, so the pipeline writes `IbsSimilarity().run(genotypes).save().get()`; leaving out `save()` gets the result without writing a file.
   - A clustering method extends `ClusteringMethod`, which is a `Calculation` and a `SavableByCluster`: `save()` writes the clusters grouped, one column per cluster. It takes K as its only constructor argument and numbers its clusters with `_numbered_by_size()`.
   - Files are written through `OutputSaver` and `CsvWriter`. Pass `keep_index=True` when the row labels matter, e.g. `GBS id`.
5. **Names come from one place.** The converted files from `Dataset`, what `analyze` writes from `Output` (a `StrEnum`, so a member is its file name; `Output.X.for_k(k)` for one file per K), genotype categories from `GenotypeCategory`, the SNP columns from `SNP_COLUMNS` (every other column is a variety), the numbers of clusters from `CLUSTER_COUNTS`, and the anomaly methods from `AnomalyMethod`.
6. **Bad data is marked, not fatal.** Invalid genotypes become `INVALID` and are dropped; the run stops only for problems that mean the wrong file (e.g. no SNP left).
7. **Tests mirror `src/`**, one folder per package.

## How to extend

**Add a preprocessing step**

1. Create `preprocessor/steps/<name>.py` with a class extending `Step`: a `name`, and `apply(table) → table` that returns a new table.
2. Add it to `GenotypePreprocessor.steps` in the right place.
3. Add `tests/preprocessor/steps/test_<name>.py`, including "the table it is given is not changed", and update `test_the_steps_in_order`.
4. Add its page to `preprocessor/`, and link it from the steps before and after it and from this page.

**Add a clustering method** (e.g. Ward)

1. Name its file in `Output`, e.g. `WARD_CLUSTERS = 'ward_clusters.csv'`.
2. Create its class in `relatedness/clustering/`, extending `ClusteringMethod`: `class WardClustering(ClusteringMethod)`, with `output_file_name()` returning `Output.WARD_CLUSTERS.for_k(self.k)` and `run(data)` ending with `self._result = self._numbered_by_size(labels, varieties)`, so it gives one row per variety, one column `K={k}`, clusters numbered from the largest.
3. Add one line to `methods` in `Clustering.run()`, with the data it takes: `('Ward', WardClustering, genotypes)` or `ibs_matrix`.
4. Add its tests, and a page in `clustering/` linked from the step before it and from this page.

**Add a score for the clusters** (e.g. Davies–Bouldin)

1. Name its file in `Output`.
2. Build it in `relatedness/clustering/` as a `Calculation` and `Savable`, whose `run(ibs_matrix, clusters)` reads the clusters through `clusters.methods`, `clusters.ks` and `clusters.of(method, k)`.
3. Run it from `Evaluation.run()`, after the silhouette.
4. Add its tests, and a page in `evaluation/`.

**Add a calculation to Relatedness** (e.g. genetic distance)

1. Build it in `relatedness/` as a `Calculation`, and list `Savable` if its result is saved.
2. Add a method to `Relatedness` that says what it is doing and runs it, e.g. `return X().run(genotypes).save().get()`, and call it from `run()`.
3. Add its tests, and its page.

**Add an anomaly method** (e.g. Mahalanobis distance)

1. Name it in `AnomalyMethod`, and add it to `VOTERS` if it should vote.
2. Create its class in `anomaly/`, extending `AnomalyDetector` (or `NeighborDetector` if it takes a number of neighbors), with `run(data)` ending with `self._result = self._scored(scores, varieties)`: one row per variety, one column `score`, higher meaning more unusual.
3. Add one line to `detectors` in `AnomalyDetection.run()`, with the data it takes.
4. Add its tests, and a page in `anomaly/` linked from the steps before and after it and from this page.

**Add an objective**

1. Put its calculations in their own package (e.g. `anomaly/`), as above.
2. Add `cli/pipeline/<name>.py` with a class whose `run()` takes the tables it needs, runs its calculations and returns its result.
3. Call it from `Analyze.run()`, after the parts it depends on, passing it their results.
4. Add `tests/cli/pipeline/test_<name>.py`, and its pages and a step in the flow above.
