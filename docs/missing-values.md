# Missing values

How missing genotypes are handled, and why this method was chosen over the others in the lecture.
See [data-format.md](data-format.md) for what `NN` is and where it appears.

## The decision

**Every SNP with at least one missing genotype (`NN`) is removed.** That is 1,984 of 44,736 SNPs (4.4%).

## Which lecture technique this is

The *Data* lecture (slide 25) lists three ways to handle missing values:

1. **Eliminate** data objects or variables
2. **Estimate** the missing values
3. **Ignore** the missing value during analysis

This is option 1: **eliminating variables**. In the table the analysis uses, each SNP is a variable (a column) and each variety is a data object (a row). SNPs are rows in `genotypes.csv` only because that file has not been flipped yet.

The lecture also gives two reasons values go missing. `NN` is the first: *"information is not collected"*, because the sequencing failed to read that position.

## Why not eliminate data objects (varieties)?

- **Every variety has at least one `NN`.** Removing each variety with a missing value would remove all 126.
- Even dropping only the 21 worst varieties would cost 17% of the samples. Those 21 are a real family group: 0.17 apart from each other against 0.42 from the rest (see [the sensitivity check](#sensitivity-check)). Objective 1 would lose one of the relationships it is meant to find.
- With only 126 objects against tens of thousands of variables, objects are the scarce resource. SNPs are plentiful.

## Why not estimate the missing values?

- **It invents data.** Filling in means guessing genotypes the lab never measured. For the 21-variety block, that is 1,323 guessed values per variety.
- **Simple estimates distort distances.** Filling a gap with the most common genotype pulls each variety toward the "average pepper". That artificially shrinks genetic differences, which is exactly what Objective 1 measures.
- **Better estimates do not fit this data.** The lecture's examples (interpolating a temperature series, census estimates) work because neighbouring values predict the missing one. For SNPs, the equivalent would be neighbouring positions, but only 7% of adjacent SNP pairs carry near-identical information, so neighbours are not reliable enough.
- **The block is missing because of a batch, not at random.** Filling it in would build values around a lab-processing artefact. Removing those SNPs removes the artefact completely.
- **The gain is negligible.** Estimating keeps just 528 more SNPs (35,572 vs 35,044) and gave identical clusters in the sensitivity check.

## Why not ignore the missing values during analysis?

- **PCA, regression and Random Forest need a complete table.** They cannot skip missing cells, so "ignore" only works for the distance matrix. Missing data would then be handled differently in each objective.
- **Distances would stop being comparable.** Ignoring `NN` pair by pair means each distance is computed over a different set of SNPs, so two distances might not be measuring the same thing.
- It also gave no different result in the sensitivity check (distance correlation 0.999).

## Why elimination is safe here

- **The cost is small:** 1,984 of 44,736 SNPs (4.4%).
- **Missing values are concentrated:** 92% of all `NN` sit in one block of 1,323 SNPs, missing in the same 21 varieties. Removing a few variables removes nearly all the missing data.
- **What remains is ample:** 35,044 SNPs after the minor allele frequency filter, about 278 times the number of varieties.
- **Every remaining value was actually measured.** Nothing is guessed.
- **It does not change the answer:** across all five variants tested, distances correlated at 0.998 or higher, and the main clusters were identical.
- **It is simple:** one rule, easy to reproduce and explain.

## Sensitivity check

Five ways of handling missing data and rare SNPs were compared on the relatedness analysis (Objective 1). Distances are the share of allele copies that differ between two varieties (Manhattan distance on the 0/1/2 encoding, divided by 2 × the number of SNPs), clustered with average linkage.

| Variant | SNPs | Distances vs. A (correlation) | Same clusters as A? (k = 3 / 5 / 8) | 21-variety group: within / to others |
|---|---|---|---|---|
| **A. Drop SNPs with any `NN`, MAF ≥ 5%** | 35,044 | — | — | 0.172 / 0.420 |
| B. Drop `NN` SNPs, no MAF filter | 42,751 | 0.998 | 1.00 / 1.00 / 0.85 | 0.152 / 0.356 |
| C. Drop > 10% `NN`, fill the rest, MAF ≥ 5% | 35,572 | 0.9999 | 1.00 / 1.00 / 1.00 | 0.172 / 0.417 |
| D. Keep everything, skip `NN` pair by pair | 36,860 | 0.999 | 1.00 / 1.00 / 0.85 | 0.172 / 0.418 |
| E. Keep the 21-variety block, fill it in | 36,860 | 0.998 | 1.00 / 1.00 / 0.85 | 0.166 / 0.409 |

In the clusters column, 1.00 means identical clusters (adjusted Rand index).

- **Relatedness barely depends on the choice.** Every variant's distances correlate at 0.998 or higher with A's, and the 3- and 5-cluster groupings are identical in all of them.
- **Dropping and filling in give the same result.** A and C agree at every level.
- **The 21 varieties are genuinely related, not only a batch.** They sit 0.17 apart from each other and 0.42 from the rest even with their missing block removed (A). Most are breeding lines named `20C…`, likely sister lines from one breeding series.
- **The tree fits the distances well.** The cophenetic correlation for A is 0.927.

These numbers come from an exploratory script. The final pipeline should reproduce them.

## Suggested paragraph for the report

> Missing genotypes (`NN`, 0.53% of calls) were handled by eliminating variables: every SNP with at least one missing call was removed (1,984 of 44,736, 4.4%). Eliminating objects was not viable, as every variety had at least one missing call and only 126 varieties were available. Estimation was avoided because 92% of missing calls formed a single block (1,323 SNPs missing in the same 21 varieties, consistent with a separate genotyping batch), where imputed values would reflect processing rather than genetics. A sensitivity analysis comparing elimination, imputation and pairwise omission showed the relatedness results were unaffected (distance correlation ≥ 0.998; identical clusters at k = 3 and 5).
