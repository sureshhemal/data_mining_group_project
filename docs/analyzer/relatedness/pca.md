# PCA (principal component analysis)

What PCA needs as input, what it does with it, and what it gives back.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [IBS similarity](ibs-similarity.md) · **Next:** [k-means](../clustering/k-means.md)

Each variety is a point with 42,752 coordinates, one per SNP: far too many to look at. PCA finds the few directions in which the varieties differ the most, and gives every variety a position along each of them. The first two directions make a map of the 126 varieties that keeps 39% of all their genetic variation.

## 1. What goes in

**The preprocessed genotypes:** the table from [encode genotypes](../preprocessor/encode-genotypes.md), one row per SNP, one column per variety, every cell 2, 1 or 0. PCA needs **coordinates**, the same as [k-means](../clustering/k-means.md): it works on the genotypes, not on the IBS matrix.

### The classes

PCA saves two tables, so there are two classes, one per file, both built on one base class.

`PrincipalComponents`, in `relatedness/pca/principal_components.py`, fits the PCA for both:

```python
class PrincipalComponents(Calculation, Savable, ABC):
    components = 10

    def _fit(self, genotypes: pd.DataFrame) -> tuple[PCA, pd.DataFrame]:
        points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')
        pca = PCA(n_components=min(self.components, *points.shape), svd_solver='full')
        pca.fit(points)

        return pca, points

    @staticmethod
    def _names(pca: PCA) -> list[str]:
        return [f'PC{number}' for number in range(1, pca.n_components_ + 1)]
```

- **`class PrincipalComponents(Calculation, Savable, ABC)`**: a calculation whose result is saved as it is, like [IBS similarity](ibs-similarity.md). `ABC` because it is only a base: its subclasses give `run()` and `output_file_name()`.
- **`components = 10`**: how many components to keep. After the 3rd, each explains under 4% of the variation (section 3), so 10 is plenty.
- **`_fit()`**:
  - `points = …` flips the table so that each **row is a variety** and its 42,752 genotypes are its coordinates, the same three steps as [k-means' flip](../clustering/k-means.md#the-flip-line-by-line).
  - `min(self.components, *points.shape)`: PCA cannot find more components than there are varieties or SNPs. On our data that is 10; on the 4-variety test workbook it is 4.
  - `svd_solver='full'`: the exact calculation. On 126 varieties it takes under a second, and it gives the same answer every run, so there is no random seed.
  - `pca.fit(points)` centres the points and finds the directions (section 2).
  - It returns the fitted `pca` and the `points`, because `PcaCoordinates` needs both.
- **`_names()`**: `PC1`, `PC2`, …, one name per component, for the columns and rows of the two tables.

The two classes, in `relatedness/pca/`:

```python
class PcaCoordinates(PrincipalComponents):
    def output_file_name(self) -> str:
        return Output.PCA_COORDINATES


class PcaExplainedVariance(PrincipalComponents):
    def output_file_name(self) -> str:
        return Output.PCA_EXPLAINED_VARIANCE
```

`pca_coordinates.csv` and `pca_explained_variance.csv`. Their `run()` methods are in section 2.

## 2. What happens

1. **Centre:** subtract each SNP's average over the 126 varieties, so every SNP is centred on 0. scikit-learn's `PCA` does this by itself. The SNPs are not rescaled: a SNP whose genotypes vary a lot weighs more than one that hardly varies.
2. **PC1:** find the direction through the points along which they are **most spread out**.
3. **PC2, PC3, …:** each next direction is the most spread out of those **at right angles** to all the ones before, so no two components repeat the same difference.
4. **Coordinates:** each variety's position along each direction: how far along PC1 it lies, along PC2, and so on.
5. **Explained variance:** the share of the total spread that each direction holds.

### A tiny example

Four varieties and two SNPs, so each variety is a point on a flat map:

| | SNP1 | SNP2 | centred (− 1, − 1) |
|---|---|---|---|
| A | 2 | 2 | (1, 1) |
| B | 2 | 1 | (1, 0) |
| C | 0 | 0 | (−1, −1) |
| D | 0 | 1 | (−1, 0) |

Both SNPs average 1, so centring subtracts 1 from each.

**PC1** is the direction (0.851, 0.526): mostly along SNP1, a little along SNP2, the line A and B on one side and C and D on the other lie along. **PC2** is at right angles to it, (−0.526, 0.851).

A variety's coordinate is its centred point multiplied, SNP by SNP, with the direction:

| | PC1 | PC2 |
|---|---|---|
| A | 1 × 0.851 + 1 × 0.526 = **1.376** | 1 × (−0.526) + 1 × 0.851 = **0.325** |
| B | 1 × 0.851 + 0 × 0.526 = **0.851** | **−0.526** |
| C | **−1.376** | **−0.325** |
| D | **−0.851** | **0.526** |

On PC1, A and B are positive and C and D negative: PC1 separates the two pairs.

**Explained variance:** the spread along PC1 is (1.376² + 0.851² + 1.376² + 0.851²) / 3 = 1.745. The total spread is the two SNPs' together, 1.333 + 0.667 = 2.0. So PC1 explains 1.745 / 2.0 = **87.3%** and PC2 the remaining **12.7%**.

The real run does the same with 42,752 SNPs instead of two, and keeps the 10 directions with the most spread.

### `run()`, line by line

**`PcaCoordinates`:**

```python
def run(self, genotypes: pd.DataFrame) -> Self:
    pca, points = self._fit(genotypes)

    self._result = pd.DataFrame(pca.transform(points), index=points.index, columns=self._names(pca))

    return self
```

- `self._fit(genotypes)`: flips and fits (section 1).
- `pca.transform(points)`: centres the points and gives each variety's coordinate on each component, an array of 126 × 10 numbers.
- `pd.DataFrame(…, index=points.index, columns=self._names(pca))`: labels the rows with the `GBS id`s and the columns `PC1` … `PC10`.

**`PcaExplainedVariance`:**

```python
def run(self, genotypes: pd.DataFrame) -> Self:
    pca, _ = self._fit(genotypes)

    shares = pd.Index(self._names(pca), name='PC')
    self._result = pd.DataFrame({'explained variance': pca.explained_variance_ratio_}, index=shares)

    return self
```

- `pca, _ = …`: only the fitted PCA is needed; `_` is Python's name for a value that is not used.
- `pca.explained_variance_ratio_`: each component's share of the total spread, from 0 to 1, largest first.
- `shares`: the row labels `PC1` … `PC10`, named `PC` so the saved CSV's first column is headed `PC`.

Both classes fit the same PCA. Fitting twice costs under a second, and keeps "one calculation, one file".

### The step

PCA is step 4 of `analyze`, after Relatedness:

```python
ibs_matrix = Relatedness().run(genotypes)
Pca().run(genotypes)
clusters = Clustering().run(genotypes, ibs_matrix)
```

`Pca`, in `cli/pipeline/pca.py`, says what it is doing, runs both calculations and saves them:

```python
class Pca:
    def run(self, genotypes: DataFrame) -> DataFrame:
        typer.echo('calculating principal components')

        coordinates = PcaCoordinates().run(genotypes).save().get()
        PcaExplainedVariance().run(genotypes).save()

        return coordinates
```

It returns the coordinates, like every step returns its result, but `Analyze.run()` does not keep them: nothing later in `analyze` uses the PCA, which is for the charts. It is a step of its own, not part of Relatedness, so that Relatedness only makes the IBS matrix the clustering needs, and `Analyze.run()` lists every step.

## 3. Our numbers

### How much each component explains

| | PC1 | PC2 | PC3 | PC4 | PC5 | PC6 | PC7 | PC8 | PC9 | PC10 |
|---|---|---|---|---|---|---|---|---|---|---|
| share | 20.6% | 18.4% | 11.3% | 3.7% | 2.8% | 2.1% | 1.8% | 1.6% | 1.4% | 1.3% |
| total so far | 20.6% | **39.1%** | **50.3%** | 54.0% | 56.7% | 58.9% | 60.6% | 62.2% | 63.7% | **64.9%** |

- **The first three stand out**, then the shares drop from 11.3% to 3.7%. Three large directions of difference fit three main groups.
- **PC1 and PC2 together keep 39.1%** of the variation, so the PC1 × PC2 map is a fair, but not complete, picture.

### Where the K = 3 clusters lie

The average position of each cluster's varieties, and their range:

| Cluster | PC1 | PC2 |
|---|---|---|
| 1 (60): paprika, cayenne, pimiento, NMCA lines | **−68.2** (−72.0 to −59.0) | **12.2** (−13.1 to 16.7) |
| 2 (45): NuMex green chiles, jalapeños | **74.0** (64.0 to 90.4) | **46.7** (8.1 to 51.7) |
| 3 (21): 20C breeding lines | **36.4** (28.9 to 43.5) | **−134.9** (−152.9 to −123.1) |

- **PC1 separates cluster 1 from the other two:** every variety of cluster 1 is below −59, every other variety above 28.
- **PC2 separates cluster 3:** all of it is below −123, all others above −14.
- So on the PC1 × PC2 map the three clusters are three separate clouds. PCA does not use the clusters at all, so this is a check from a different method that the three groups are real.

NuMex Big Jim (GBS001) is at PC1 = 68.8, PC2 = 50.4, and Sandia (GBS002) at 69.9, 51.0: side by side in cluster 2.

### A map, not the whole picture

The map keeps the differences **between** the groups, but not most of the differences **within** them. Big Jim and Sandia are 112.5 apart over all 42,752 SNPs (the Euclidean distance on the [k-means](../clustering/k-means.md) page), but only 20.0 apart over the 10 components, and 1.3 apart on PC1 and PC2. The rest of their difference is spread over many small components that are not kept. Two varieties close together on the map are in the same group, but not necessarily near-identical.

## 4. What comes out

**`pca_coordinates.csv`**: one row per variety, one column per component:

```
GBS id  PC1     PC2     PC3     …  PC10
GBS001  68.76   50.39   -73.43  …
GBS002  69.91   51.01   -59.73  …
…  (126 rows × 10 columns)
```

**`pca_explained_variance.csv`**: one row per component, the share as a number from 0 to 1:

```
PC    explained variance
PC1   0.2063
PC2   0.1843
…  (10 rows)
```

```
calculating principal components
  pca_coordinates.csv    126 rows × 10 columns
  saved to <PROCESSED_DATA_DIR>/pca_coordinates.csv
  pca_explained_variance.csv     10 rows × 1 columns
  saved to <PROCESSED_DATA_DIR>/pca_explained_variance.csv
```

**Not included:** the charts. The [notebook](../../../notebooks/03_relatedness.ipynb) draws them from these two files.

**The sign of a component is arbitrary:** a direction turned the other way round explains the same spread, so PC1 could as well put cluster 1 on the positive side. Only the positions relative to each other matter. With `svd_solver='full'` the sign is the same on every run.

## 5. What comes with it

- **`relatedness/pca/`**: `PrincipalComponents` (the base), `PcaCoordinates` and `PcaExplainedVariance`.
- **`Output.PCA_COORDINATES`** = `pca_coordinates.csv`, **`Output.PCA_EXPLAINED_VARIANCE`** = `pca_explained_variance.csv`.
- **No new dependency:** `PCA` is part of scikit-learn.
- **Tests** (`tests/relatedness/pca/`), on four varieties in two groups (GBS001 and GBS002 mostly 2, GBS003 and GBS004 mostly 0):
  - PC1 separates the two groups
  - each component is centred on 0
  - the shares go from the largest down, and all components together explain all the variation
  - one row per variety and one column per component; one row per component
  - no more components than varieties or SNPs, and 10 at most
  - the input is not changed
  - the file names
- **`cli/pipeline/pca.py`:** `Pca`, step 4 of `analyze`.
- **Tests** (`tests/cli/pipeline/test_pca.py`): Pca saves both files, returns the coordinates and says what it is doing.
