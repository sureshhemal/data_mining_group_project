# Drop unused columns

Preprocessing step 1 of 4: remove the columns of the genotype table that hold no information.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [loading](../load/loading.md) · **Next:** [categorize genotypes](categorize-genotypes.md)

## The preprocessor

`Preprocessing().run(genotypes)` runs `GenotypePreprocessor`, which passes the table through four steps in order. Each step takes the table the one before it returned and gives back a new one; the table it is given is never changed.

```python
steps = (
    DropUnusedColumns(),
    CategorizeGenotypes(),
    DropUnusableSnps(),
    EncodeGenotypes({BOTH_COMMON: 2, BOTH_RARE: 0, MIXED: 1}),
)

table = genotypes
for step in self.steps:
    table = step.apply(table)
```

| # | Step | Does | Real data |
|---|---|---|---|
| 1 | **drop unused columns** (this page) | drops 7 columns that are the same in every row | 44,736 × 137 → 44,736 × 130 |
| 2 | [categorize genotypes](categorize-genotypes.md) | turns each genotype into a category: both common, mixed, both rare, missing, invalid | 44,736 × 130 |
| 3 | [drop unusable SNPs](drop-unusable-snps.md) | drops every SNP with a missing or invalid genotype | 42,752 × 130 |
| 4 | [encode genotypes](encode-genotypes.md) | turns each category into 2, 1 or 0 | 42,752 × 130 |

## 1. What goes in

The genotype table from [loading](../load/loading.md): 44,736 SNPs × 137 columns, all text.

## 2. What happens

Seven of the 11 SNP columns are part of the HapMap file layout but hold the same value in every one of the 44,736 rows:

| Column | Value in every row |
|---|---|
| `strand` | `+` |
| `assembly#`, `center`, `protLSID`, `assayLSID`, `panelLSID`, `QCcode` | `NA` |

A column that is the same for every SNP cannot tell SNPs or varieties apart, so it is dropped. Four SNP columns are kept:

| Column | Kept because |
|---|---|
| `rs#` | the SNP's ID |
| `alleles` | the two letters at the SNP, most common first; [categorize genotypes](categorize-genotypes.md) needs it |
| `chrom`, `pos` | where the SNP is in the genome |

These four are `SNP_COLUMNS` in the code: every other column is a variety.

```
before   rs#  alleles chrom pos  strand assembly# center protLSID assayLSID panelLSID QCcode  GBS001 GBS002 …
after    rs#  alleles chrom pos                                                              GBS001 GBS002 …
```

## 3. The code, line by line

```python
class DropUnusedColumns(Step):
    name = 'unused columns'
```

- **`class DropUnusedColumns(Step)`**: a preprocessing step. `Step` (`preprocessor/steps/step.py`) is the shape every step shares: a `name`, and `apply(table)`, which returns a new table and never changes the one it is given. `GenotypePreprocessor` calls `apply()` on each step in turn.
- **`name = 'unused columns'`**: a short label for the step.

`apply()`, and the column list it uses, defined above the class:

```python
UNUSED_COLUMNS = ('strand', 'assembly#', 'center', 'protLSID', 'assayLSID', 'panelLSID', 'QCcode')


def apply(self, table: pd.DataFrame) -> pd.DataFrame:
    return table.drop(columns=list(UNUSED_COLUMNS), errors='ignore')
```

- **`UNUSED_COLUMNS`**: the seven column names, in one place.
- **`table.drop(columns=list(UNUSED_COLUMNS))`** returns a new table without them. `list()` is needed because pandas reads a tuple given to `drop` as the name of *one* column.
- **`errors='ignore'`**: a listed column that is not there is skipped instead of stopping the run, because it is already gone.

## 4. What comes out

The same 44,736 SNPs, now 130 columns: the 4 SNP columns and the 126 varieties. Genotypes are still text (`GG`, `CT`, `NN`, …).

It goes to the next step, [categorize genotypes](categorize-genotypes.md).
