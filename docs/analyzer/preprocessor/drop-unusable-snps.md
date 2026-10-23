# Drop unusable SNPs

Preprocessing step 3 of 4: remove every SNP that has a missing or invalid genotype in any variety.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [categorize genotypes](categorize-genotypes.md) · **Next:** [encode genotypes](encode-genotypes.md)

## 1. What goes in

The table from [categorize genotypes](categorize-genotypes.md): 44,736 SNPs × 130 columns, every genotype a category.

## 2. What happens

**A SNP is dropped if at least one variety's genotype there is `MISSING` or `INVALID`.** The varieties are all kept.

Every method after this step (IBS, k-means, PCA, regression) needs a number in every cell. A missing genotype has no number, so something has to give. There are three ways to handle missing values: eliminate, estimate, or ignore. This step eliminates **SNPs** (variables), because the other choices are worse here:

- **Eliminating varieties instead is impossible.** Every one of the 126 varieties has at least 6 `NN`, so dropping each variety with a missing value would drop them all.
- **Estimating would invent data.** Filling a gap means guessing a genotype the lab never measured. Filling it with the most common genotype pulls each variety towards the "average pepper", which shrinks exactly the differences Objective 1 measures.
- **Ignoring them would make distances incomparable.** Skipping `NN` pair by pair means each distance is computed over a different set of SNPs, and methods such as PCA and k-means cannot skip a cell at all.

**Elimination is cheap here,** because the missing values are concentrated:

- 1,984 of 44,736 SNPs have a missing genotype: **4.4%**.
- **92% of all `NN`** (27,783 of 30,099) sit in one block: **1,323 SNPs missing in the same 21 varieties**, 16 of them `20C…` breeding lines. That looks like a separate lab batch. Dropping those SNPs removes the batch effect completely.
- 42,752 SNPs remain, about 340 for every variety, and every remaining value was actually measured.

**If no SNP is left, the run stops** with `no SNP is left: all … have a missing or invalid genotype; is this the right file?`. That means a wrong file, not a few bad genotypes.

### With our numbers

| | SNPs |
|---|---|
| Before | 44,736 |
| With a missing genotype | 1,984 |
| With an invalid genotype | 0 |
| **After** | **42,752** |

How many varieties are missing at each dropped SNP:

| Varieties with `NN` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 11 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SNPs | 354 | 122 | 54 | 28 | 13 | 11 | 30 | 24 | 2 | 1 | 1,323 |

The first SNP to go is `SCM002812.1_756857` (`A/G`): 125 varieties are fine there (101 both common, 17 both rare, 7 mixed), but one is `NN`, so the whole SNP is dropped.

## 3. The code, line by line

```python
class DropUnusableSnps(Step):
    name = 'unusable SNPs'
```

- **`class DropUnusableSnps(Step)`**: a preprocessing step. `Step` (`preprocessor/steps/step.py`) is the shape every step shares: a `name`, and `apply(table)`, which returns a new table and never changes the one it is given. `GenotypePreprocessor` calls `apply()` on each step in turn.
- **`name = 'unusable SNPs'`**: a short label for the step.

`apply()`, and the categories it drops, defined above the class:

```python
UNUSABLE = (GenotypeCategory.MISSING, GenotypeCategory.INVALID)


def apply(self, table: pd.DataFrame) -> pd.DataFrame:
    genotypes = table.drop(columns=list(SNP_COLUMNS))
    unusable = genotypes.isin(UNUSABLE).any(axis=1)
    usable = table[~unusable]

    if usable.empty and not table.empty:
        raise ValueError(
            f'no SNP is left: all {len(table)} have a missing or invalid genotype; is this the right file?'
        )

    return usable
```

- **`UNUSABLE`**: the two categories that make a SNP unusable.
- **`genotypes = table.drop(columns=list(SNP_COLUMNS))`**: only the variety columns, so the check looks at genotypes only.
- **`genotypes.isin(UNUSABLE)`**: a True/False table, True where a genotype is missing or invalid.
- **`.any(axis=1)`**: one True/False per SNP (row): True if **any** variety is unusable there.
- **`table[~unusable]`**: keeps the rows where that is False. `~` flips True and False.
- **`if usable.empty and not table.empty: raise …`**: stops if every SNP was dropped. An empty table coming in is left alone.

## 4. What comes out

42,752 SNPs × 130 columns, still categories, but only `BOTH_COMMON`, `MIXED` and `BOTH_RARE` are left.

It goes to the next step, [encode genotypes](encode-genotypes.md).
