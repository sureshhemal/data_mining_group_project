# IBS similarity

How genetically similar every pair of varieties is: the share of allele copies they have in common, from 0 to 1.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [encode genotypes](../preprocessor/encode-genotypes.md) · **Next:** [k-means](../clustering/k-means.md)

## 1. What goes in

The preprocessed genotypes from [encode genotypes](../preprocessor/encode-genotypes.md): one row per SNP, one column per variety, every cell the copies of the common letter (2, 1 or 0).

```
rs#                alleles chrom pos    GBS001 GBS002 …
SCM002812.1_12419  G/A     1     12419  2      2
SCM002812.1_13303  C/T     1     13303  1      2
…  (42,752 SNPs, 126 varieties)
```

## 2. What happens

For each pair of varieties A and B, count at every SNP how many of the two copies differ: $|A_k - B_k|$, which is 0, 1 or 2 thanks to the [encoding](../preprocessor/encode-genotypes.md). Add these up over all SNPs, and divide by the most copies that could differ:

$$
IBS(A, B) = 1 - \frac{\sum_{k=1}^{m} |A_k - B_k|}{2m}
$$

- $A_k$, $B_k$: the genotypes of A and B at SNP $k$, as 2, 1 or 0.
- $m$: the number of SNPs, 42,752.
- $2m$: at most both copies differ at every SNP.

| IBS | Means |
|---|---|
| 1 | the same genotype at every SNP |
| 0 | opposite at every SNP (`GG` vs `AA` everywhere) |

The same result comes from scoring each SNP and averaging: a SNP scores $1 - |A_k - B_k| / 2$, so 1 when both copies match, 0.5 when one differs, 0 when both differ.

**Why this measure.** A SNP is an **ordinal** attribute with three ordered values, both rare (0) < mixed (1) < both common (2), and the similarity of an ordinal attribute is $1 - |p - q| / (n - 1)$ with $n = 3$ values. IBS is that score averaged over every SNP. The sum $\sum |A_k - B_k|$ is the **Manhattan distance** between the two varieties, so $IBS = 1 - L_1 / 2m$. Other measures fit less well:

- **Simple matching or Hamming** treat a genotype as a name, so `GG` vs `GA` would count as a full mismatch instead of half.
- **Euclidean distance** squares the differences, so one complete swap would weigh as much as four half-differences.
- **Jaccard** ignores shared 0s, but a shared `AA` is as informative as a shared `GG`.

### With our numbers: GBS001 vs GBS002

**Six SNPs, by hand.** NuMex Big Jim (GBS001) and Sandia (GBS002), at six SNPs picked to show every kind of difference:

| `rs#` | `alleles` | GBS001 | GBS002 | $\lvert A - B \rvert$ | Meaning |
|---|---|---|---|---|---|
| `…_12419` | G/A | GG → 2 | GG → 2 | **0** | both copies match |
| `…_13303` | C/T | CT → 1 | CC → 2 | **1** | one copy differs |
| `…_13318` | C/T | CT → 1 | CC → 2 | **1** | one copy differs |
| `…_105050` | A/G | AA → 2 | GG → 0 | **2** | both copies differ |
| `…_317128` | A/T | TT → 0 | TT → 0 | **0** | both match; sharing the rare letter counts too |
| `…_564445` | G/A | AA → 0 | GG → 2 | **2** | both copies differ |
| | | | **Total** | **6** | |

With $m = 6$, at most 12 copies could differ, and 6 do:

$$
IBS = 1 - \frac{6}{12} = 0.50
$$

**All 42,752 SNPs.**

| $\lvert A - B \rvert$ | SNPs | Copies that differ |
|---|---|---|
| 0 (same genotype) | 37,569 | 0 |
| 1 (one copy differs) | 2,692 | 2,692 |
| 2 (both copies differ) | 2,491 | 4,982 |
| **Total** | **42,752** | **7,674** |

$$
IBS = 1 - \frac{7{,}674}{2 \times 42{,}752} = 1 - \frac{7{,}674}{85{,}504} = 0.9102
$$

The two share about 91% of their allele copies, and 88% of their SNPs have identical genotypes. The six hand-picked SNPs were far more different than a typical one.

**Every pair.** `IbsSimilarity` repeats this for all 126 × 125 / 2 = 7,875 pairs. The top-left corner of the matrix:

| GBS id | GBS001 | GBS002 | GBS003 |
|---|---|---|---|
| **GBS001** | 1.0 | 0.9102 | 0.9118 |
| **GBS002** | 0.9102 | 1.0 | 0.9069 |
| **GBS003** | 0.9118 | 0.9069 | 1.0 |

| | Pair | IBS |
|---|---|---|
| Most similar | GBS924 and GBS925 | 0.9910 |
| Least similar | GBS301 and GBS359 | 0.5701 |

These are shares of allele copies at the 42,752 SNPs, not of the whole genome.

## 3. The code, line by line

```python
class IbsSimilarity(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.IBS_SIMILARITY
```

- **`class IbsSimilarity(Calculation, Savable)`**: a calculation whose result is saved. `Calculation` asks for `run()` and gives `get()`; `Savable` asks for `output_file_name()` and gives `save()`. `Calculation` is listed first so that its `get()` is the one `save()` uses; the other order cannot be created.
- **`output_file_name()`**: the file `save()` writes, `ibs_similarity.csv`.

`run()`:

```python
def run(self, genotypes: pd.DataFrame) -> Self:
    varieties = [col for col in genotypes.columns if col not in SNP_COLUMNS]

    number_of_snps = len(genotypes)

    similarity = pd.DataFrame(
        np.eye(len(varieties)),
        index=pd.Index(varieties, name='GBS id'),
        columns=varieties,
    )

    for first, second in combinations(varieties, 2):
        differences = (genotypes[first] - genotypes[second]).abs().sum()

        score = 1 - differences / (2 * number_of_snps)

        similarity.at[first, second] = score
        similarity.at[second, first] = score

    self._result = similarity

    return self
```

- **`varieties`**: the variety columns, every column that is not a SNP column.
- **`number_of_snps = len(genotypes)`**: $m$, one row per SNP.
- **`np.eye(len(varieties))`**: a 126 × 126 table with 1 on the diagonal and 0 elsewhere. A variety is identical to itself, so the diagonal is already right; the loop fills the rest. The rows are labelled `GBS id`, so the saved file's first column is headed `GBS id`.
- **`combinations(varieties, 2)`**: every pair once: (GBS001, GBS002), (GBS001, GBS003), … 7,875 pairs.
- **`(genotypes[first] - genotypes[second]).abs().sum()`**: $\sum |A_k - B_k|$: subtract the two columns SNP by SNP, drop the sign, add up.
- **`score = 1 - differences / (2 * number_of_snps)`**: the formula.
- **`similarity.at[first, second] = score`** and **`.at[second, first]`**: the matrix is symmetric, so each pair fills two cells.
- **`self._result = similarity`** and **`return self`**: keep the matrix for `get()`, and return the object so `.save().get()` can follow.

`Relatedness` runs it as one chain:

```python
IbsSimilarity().run(genotypes).save().get()
```

## 4. What comes out

**`ibs_matrix`:** 126 × 126, one row and one column per variety, rows labelled `GBS id`, values from 0 to 1, 1 on the diagonal, symmetric. It is saved as `ibs_similarity.csv`:

```
calculating IBS similarity
  ibs_similarity.csv    126 rows × 126 columns
  saved to <PROCESSED_DATA_DIR>/ibs_similarity.csv
```

`Analyze` passes it to [clustering](../clustering/k-means.md), together with the preprocessed genotypes. K-means does not use it (it needs the genotypes as coordinates); the other clustering methods and the silhouette score will, as the distance 1 − IBS.
