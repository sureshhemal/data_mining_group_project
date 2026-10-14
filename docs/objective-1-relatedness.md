# Objective 1: genetic relatedness

What Objective 1 asks, and what each of its methods and outputs means, with a small worked example.

> **Research question:** How genetically similar or different are the chile pepper varieties based on SNP markers?
>
> **Methods:** Identity-by-State (IBS) similarity matrix, genetic distance matrix, hierarchical clustering, PCA visualization
>
> **Outputs:** IBS similarity matrix (`ibs_similarity.csv`), genetic distance matrix, dendrogram, PCA plot
>
> **Status:** IBS similarity is implemented and tested. Genetic distance matrix, hierarchical clustering, and PCA are planned.


## A tiny example

Four made-up peppers and five DNA spots. The real data has 126 peppers and about 35,000 spots.

```
            spot1  spot2  spot3  spot4  spot5
Pepper A     GG     CC     TT     AA     GG
Pepper B     GG     CC     TT     AA     AG
Pepper C     AA     TT     CC     GG     AA
Pepper D     AA     TT     CC     AG     AA
```

## Research question

Which peppers have nearly the same DNA (close relatives), and which have very different DNA (distant)? "SNP markers" are the DNA spots being compared.

## Method 1: IBS similarity and genetic distance matrix

### IBS similarity (implemented)

Identity-by-State (IBS) similarity measures how genetically similar two chile pepper varieties are based on their SNP genotypes.

The analysis uses the 42,752 SNPs retained by the existing genotype preprocessor. All 126 varieties are compared against each other, producing a 126 × 126 similarity matrix.

The `GenotypePreprocessor` converts genotypes directly into numerical values by counting copies of the common allele at each SNP:

- **2:** Both alleles are common (homozygous).
- **1:** One common and one rare allele (heterozygous).
- **0:** Both alleles are rare (homozygous).

`IbsSimilarity` uses these preprocessed values directly to calculate pairwise genetic similarity. No additional genotype encoding occurs during the IBS calculation.

For each pair of varieties, IBS similarity is calculated as:

$$
IBS(A,B) = 1 - \frac{\sum_{k=1}^{m}|A_k-B_k|}{2m}
$$

Where:

- `A_k` is the allele-copy count for variety A at SNP k.
- `B_k` is the allele-copy count for variety B at SNP k.
- `m` is the number of retained SNPs (42,752 for the real dataset).
- `2m` is the maximum possible number of allele-copy differences.

The resulting similarity score ranges from 0 to 1:

- **1.0:** Identical genotypes across the retained SNPs.
- **0.0:** Opposite homozygous genotypes at every retained SNP.
- **Values closer to 1:** Greater genetic similarity.

The similarity matrix is saved to `storage/data/processed/ibs_similarity.csv` when running `uv run chile-pepper analyze`.

The current implementation does not apply minor allele frequency (MAF) filtering or transpose the SNP table.


### Genetic distance (planned)

Genetic distance measures how different two chile pepper varieties are based on their SNP genotypes. Unlike IBS similarity, where higher values indicate greater similarity, genetic distance uses lower values to indicate greater similarity.

Because our IBS similarity calculation already measures shared allele copies, genetic distance can be calculated directly from the similarity matrix:

$$
D(A,B) = 1 - IBS(A,B)
$$

A genetic distance of 0 means two varieties have identical genotypes across the retained SNPs, while a distance of 1 means they have opposite homozygous genotypes at every retained SNP.

The following example compares four peppers across five SNPs. Each pair's allele-copy differences are added together and divided by the maximum possible number of differences (2 copies × 5 SNPs = 10).

```
        A     B     C     D
A      0    0.1   1.0   0.9
B     0.1    0    0.9   0.8
C     1.0   0.9    0    0.1
D     0.9   0.8   0.1    0
```

For example, A and B differ only at spot 5 (`GG` vs `AG`): 1 letter out of 10, so 0.1. They are very similar. A and C differ at every letter, so 1.0.

For the real dataset, the genetic distance matrix will also be 126 × 126, representing the genetic differences between every pair of chile pepper varieties. It can be calculated by subtracting each value in `ibs_similarity.csv` from 1.

The IBS similarity matrix is already implemented and saved by `analyze`. Generating and saving the genetic distance matrix is planned for a future stage.

### Results from the real dataset

The IBS similarity calculation compared all 126 chile pepper varieties using 42,752 SNP markers retained after preprocessing. This produced a symmetric 126 × 126 similarity matrix containing 7,875 unique variety pairs, excluding self-comparisons.

The analysis identified the following pairs:

| Comparison | Variety 1 | Variety 2 | IBS similarity | Genetic distance |
|---|---|---|---|---|
| Most similar | GBS924 | GBS925 | 0.990983 | 0.009017 |
| Least similar | GBS301 | GBS359 | 0.570079 | 0.429921 |

**Most similar pair:** GBS924 and GBS925 have an IBS similarity of approximately 99.10%. Their SNP genotypes are highly similar, suggesting that these varieties may be closely genetically related.

**Least similar pair:** GBS301 and GBS359 have an IBS similarity of approximately 57.01%. Their genetic distance of 0.429921 indicates substantially greater differences across the analyzed SNPs.

These similarity percentages describe allele-copy similarity across the retained SNP markers, not overall whole-genome DNA identity.

The similarity matrix is stored in `storage/data/processed/ibs_similarity.csv`. These results provide the foundation for hierarchical clustering and PCA, which will be implemented in later stages.

## Method 2: hierarchical clustering

**Build a family tree from the table**, joining the closest pairs first:

1. The closest pairs are A–B (0.1) and C–D (0.1), so each pair is joined.
2. Next, the two groups {A, B} and {C, D} are joined. They are far apart (about 0.9).

"Hierarchical" means groups are built inside groups: pairs join into small families, and small families join into bigger ones.

## Method 3: PCA visualization

**Squash all the DNA spots into a 2-D map.** Each pepper has thousands of numbers, which cannot be drawn directly. PCA finds the two directions in which the peppers differ most and uses them as the x and y axes. Peppers with similar DNA land close together.

```
   ▲
   │  A●●B
   │
   │
   │              C●●D
   └──────────────────►
```

## Output 1: dendrogram

The **family tree** from Method 2, drawn as a picture:

```
    ┌──────────┐          ← joined late: distant relatives
  ┌─┴─┐      ┌─┴─┐        ← joined early: close relatives
  A   B      C   D
```

The height where two branches meet shows how different they are: low means close relatives, high means distant.

## Output 2: PCA plot

The **map** from Method 3: one dot per pepper. Clumps of dots are genetic families.

## Why both outputs

They are two views of the same distances. The **tree** shows the exact order in which peppers group together. The **map** shows the overall picture at a glance. If both show the same families, the result is more trustworthy.

An exploratory check of the real data suggests three families: 45 named varieties (NuMex Big Jim, Sandia, …), 60 accessions named `NMCA…`, and 21 breeding lines named `20C…`. The final analysis should confirm this.
