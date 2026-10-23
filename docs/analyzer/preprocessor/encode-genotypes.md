# Encode genotypes

Preprocessing step 4 of 4: turn every genotype category into a number, the copies of the common letter.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [drop unusable SNPs](drop-unusable-snps.md) · **Next:** [IBS similarity](../relatedness/ibs-similarity.md)

## 1. What goes in

The table from [drop unusable SNPs](drop-unusable-snps.md): 42,752 SNPs × 130 columns, every genotype `BOTH_COMMON`, `MIXED` or `BOTH_RARE`.

## 2. What happens

Every method after this calculates with numbers, so each category becomes one. **The number is how many copies of the common letter the genotype has:**

| Category | For `G/A` | Copies of G | Number |
|---|---|---|---|
| `BOTH_COMMON` | `GG` | 2 | **2** |
| `MIXED` | `GA` | 1 | **1** |
| `BOTH_RARE` | `AA` | 0 | **0** |

**Why this order.** The gap between two numbers is then exactly the number of letters that differ:

| Pair | Letters that differ | Gap |
|---|---|---|
| `GG` vs `GA` | 1 | 2 − 1 = **1** |
| `GG` vs `AA` | 2 | 2 − 0 = **2** |
| `GA` vs `AA` | 1 | 1 − 0 = **1** |

```
AA ─── GA ─── GG
 0      1      2
```

So a distance built from these numbers measures **how much of the DNA differs**. The other order the group considered (both common 2, both rare 1, mixed 0) puts `GA` at the far end: one letter of difference would count double, and a complete swap only half. Counting copies is also the standard coding in genetics, so results are easier to compare with published work.

The numbers are stored as `int8` (whole numbers from −128 to 127), one byte each instead of eight, which keeps the table small: 15.5 MB, against 314 MB for the text table that was loaded.

### With our numbers

GBS001 (NuMex Big Jim) and GBS002 (Sandia) at the first three SNPs:

| `rs#` | `alleles` | GBS001 | GBS002 |
|---|---|---|---|
| `SCM002812.1_12419` | G/A | both common → **2** | both common → **2** |
| `SCM002812.1_13303` | C/T | mixed → **1** | both common → **2** |
| `SCM002812.1_13318` | C/T | mixed → **1** | both common → **2** |

All 42,752 × 126 = 5,386,752 numbers:

| Number | Genotypes | Share |
|---|---|---|
| 2 | 4,243,437 | 78.8% |
| 1 | 207,544 | 3.9% |
| 0 | 935,771 | 17.4% |

## 3. The code, line by line

```python
class EncodeGenotypes(Step):
    name = 'encode'
```

- **`class EncodeGenotypes(Step)`**: a preprocessing step. `Step` (`preprocessor/steps/step.py`) is the shape every step shares: a `name`, and `apply(table)`, which returns a new table and never changes the one it is given. `GenotypePreprocessor` calls `apply()` on each step in turn. Unlike the other steps, it takes an argument when it is made: the numbers.
- **`name = 'encode'`**: a short label for the step.

The numbers are given when the step is made, in `GenotypePreprocessor`:

```python
EncodeGenotypes(
    {
        GenotypeCategory.BOTH_COMMON: 2,
        GenotypeCategory.BOTH_RARE: 0,
        GenotypeCategory.MIXED: 1,
    }
)
```

```python
ENCODED = (GenotypeCategory.BOTH_COMMON, GenotypeCategory.BOTH_RARE, GenotypeCategory.MIXED)


def __init__(self, numbers: Mapping[GenotypeCategory, int]):
    missing = [str(category) for category in ENCODED if category not in numbers]
    extra = [str(category) for category in numbers if category not in ENCODED]
    if missing:
        raise ValueError(f'the encoding must give a number for: {", ".join(missing)}')
    if extra:
        raise ValueError(f'the encoding cannot give a number for: {", ".join(extra)}')

    self.numbers = MappingProxyType(dict(numbers))
```

- **`ENCODED`**: the three categories left after [drop unusable SNPs](drop-unusable-snps.md). Each needs a number, and nothing else may have one.
- **`missing`, `extra`**: the categories the given numbers leave out, and any they wrongly include (such as `MISSING`). Either one stops the step from being made, so a wrong encoding fails at once instead of producing a broken table.
- **`MappingProxyType(dict(numbers))`**: a read-only copy, so the numbers cannot be changed afterwards.

```python
def apply(self, table: pd.DataFrame) -> pd.DataFrame:
    genotypes = table.drop(columns=list(SNP_COLUMNS))
    numbers = genotypes.apply(lambda column: column.map(self.numbers)).astype('int8')
    return table.assign(**numbers)
```

- **`genotypes`**: only the variety columns.
- **`column.map(self.numbers)`**: replaces each category in a column with its number; `.apply(...)` does it for every column.
- **`.astype('int8')`**: stores the numbers in one byte each.
- **`table.assign(**numbers)`**: a new table with the variety columns replaced by the numbers; the SNP columns are unchanged.

## 4. What comes out

**The preprocessed genotypes:** 42,752 SNPs × 130 columns, every genotype 2, 1 or 0.

```
rs#                alleles chrom pos    GBS001 GBS002 …
SCM002812.1_12419  G/A     1     12419  2      2
SCM002812.1_13303  C/T     1     13303  1      2
…  (42,752 SNPs, 126 varieties)
```

This is the end of the preprocessor. `Preprocessing` saves the table:

```
preprocessing genotypes
  preprocessed_genotypes.csv  42752 rows × 130 columns
  saved to <PROCESSED_DATA_DIR>/preprocessed_genotypes.csv
```

and hands it to the next steps: [IBS similarity](../relatedness/ibs-similarity.md), and then [k-means](../clustering/k-means.md).
