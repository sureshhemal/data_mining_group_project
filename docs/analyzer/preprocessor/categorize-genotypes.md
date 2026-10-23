# Categorize genotypes

Preprocessing step 2 of 4: compare every genotype with its SNP's two letters, and sort it into a category.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [drop unused columns](drop-unused-columns.md) · **Next:** [drop unusable SNPs](drop-unusable-snps.md)

## 1. What goes in

The table from [drop unused columns](drop-unused-columns.md): 44,736 SNPs, the 4 SNP columns and 126 varieties, genotypes as text.

```
rs#                alleles chrom pos    GBS001 GBS002 …
SCM002812.1_12419  G/A     1     12419  GG     GG
SCM002812.1_13303  C/T     1     13303  CT     CC
…
```

## 2. What happens

**A genotype is two letters**, one from each copy of the chromosome (one from each parent). At each SNP only two letters occur across the varieties, and `alleles` lists them **most common first**: `G/A` means G is the common letter and A the rare one.

So each genotype is sorted by how many of its letters are the common one:

| Category | For `G/A` | Meaning |
|---|---|---|
| `BOTH_COMMON` | `GG` | both copies have the common letter |
| `MIXED` | `GA` or `AG` | one copy of each |
| `BOTH_RARE` | `AA` | both copies have the rare letter |
| `MISSING` | `NN` | the lab could not read this position |
| `INVALID` | anything else, e.g. `TT`, or any genotype of a SNP whose `alleles` is malformed | |

**The same letters can be a different category at a different SNP.** `AA` is `BOTH_COMMON` at an `A/G` SNP but `BOTH_RARE` at a `G/A` SNP. Only the SNP's `alleles` decides.

**One SNP has a single letter.** `SCM002822.1_200461084` has `alleles` `G`: every variety has the same letter there. `G` alone is valid, and `GG` is `BOTH_COMMON`.

**Nothing stops the run.** A genotype that makes no sense becomes `INVALID`, and the [next step](drop-unusable-snps.md) decides what to do with it.

### With our numbers

GBS001 (NuMex Big Jim) and GBS002 (Sandia) at the first three SNPs:

| `rs#` | `alleles` | GBS001 | GBS002 |
|---|---|---|---|
| `SCM002812.1_12419` | G/A | GG → both common | GG → both common |
| `SCM002812.1_13303` | C/T | CT → mixed | CC → both common |
| `SCM002812.1_13318` | C/T | CT → mixed | CC → both common |

All 44,736 × 126 = 5,636,736 genotypes:

| Category | Genotypes | Share |
|---|---|---|
| both common | 4,422,104 | 78.4% |
| both rare | 968,996 | 17.2% |
| mixed | 215,537 | 3.8% |
| missing | 30,099 | 0.53% |
| invalid | 0 | 0% |

No genotype in the real data is invalid; the category is there so a wrong file cannot slip through.

## 3. The code, line by line

```python
class CategorizeGenotypes(Step):
    name = 'categorize'
```

- **`class CategorizeGenotypes(Step)`**: a preprocessing step. `Step` (`preprocessor/steps/step.py`) is the shape every step shares: a `name`, and `apply(table)`, which returns a new table and never changes the one it is given. `GenotypePreprocessor` calls `apply()` on each step in turn.
- **`name = 'categorize'`**: a short label for the step.

`apply()`, a few lines at a time:

```python
def apply(self, table: pd.DataFrame) -> pd.DataFrame:
    chile_sample_column_names = [column for column in table.columns if column not in SNP_COLUMNS]
    chile_sample_columns_as_table = table[chile_sample_column_names]
```

- The variety columns: every column that is not one of the 4 SNP columns.

```python
alleles = table['alleles']

common = alleles.str[0]
rare = alleles.str[2:]
```

- **`common`**: the first letter of `alleles` for each SNP (`'G'` from `'G/A'`).
- **`rare`**: everything after `X/` (`'A'` from `'G/A'`); empty for the single-letter SNP `'G'`.

```python
first = chile_sample_columns_as_table.apply(lambda column: column.str[0:1])
second = chile_sample_columns_as_table.apply(lambda column: column.str[1:2])
```

- Splits every genotype into its two letters: `'CT'` → `first` `'C'`, `second` `'T'`.

```python
is_first_letter_is_common_letter = first.eq(common, axis=0)
is_first_letter_is_rare_letter = first.eq(rare, axis=0)
is_second_letter_is_common_letter = second.eq(common, axis=0)
is_second_letter_is_rare_letter = second.eq(rare, axis=0)
```

- Four True/False tables: is each letter the SNP's common letter, or its rare letter? `axis=0` compares each row with **its own** SNP's letter.

```python
valid_alleles = self.is_valid_single_allele(alleles) | self.is_valid_allele_pair(alleles)

is_in_sensible_category = chile_sample_columns_as_table.apply(lambda column: (column.str.len() == 2) & valid_alleles)
```

- **`valid_alleles`**: True for a SNP whose `alleles` is two different DNA letters (`G/A`) or one (`G`).
- **`is_in_sensible_category`**: True where the genotype has exactly two characters **and** its SNP's `alleles` is valid. Everything else will be `INVALID`.

```python
categories = (
    pd.DataFrame(data=GenotypeCategory.INVALID, …)
    .mask(first.eq('N') & second.eq('N'), GenotypeCategory.MISSING)
    .mask(is_first_letter_is_common_letter & is_second_letter_is_common_letter, GenotypeCategory.BOTH_COMMON)
    .mask(is_first_letter_is_rare_letter & is_second_letter_is_rare_letter, GenotypeCategory.BOTH_RARE)
    .mask(
        (is_first_letter_is_common_letter & is_second_letter_is_rare_letter)
        | (is_first_letter_is_rare_letter & is_second_letter_is_common_letter),
        GenotypeCategory.MIXED,
    )
    .where(is_in_sensible_category, GenotypeCategory.INVALID)
)
```

- **Start with every cell `INVALID`**, then overwrite the ones that match a category. Whatever matches nothing stays `INVALID`.
- **`.mask(condition, value)`** puts `value` where `condition` is True:
  - both letters `N` → `MISSING`
  - both common → `BOTH_COMMON`
  - both rare → `BOTH_RARE`
  - one common and one rare, in either order → `MIXED`
- **`.where(is_in_sensible_category, INVALID)`** keeps the category only where the genotype is two characters and its SNP's `alleles` is valid; everywhere else it goes back to `INVALID`.

```python
return table.assign(**categories)
```

- Returns a new table with the variety columns replaced by their categories. The SNP columns are unchanged.

The two checks `valid_alleles` uses, at the end of the class:

```python
@staticmethod
def is_valid_allele_pair(alleles: Series) -> Series:
    return alleles.str.fullmatch(r'[ACGT]/[ACGT]') & (alleles.str[0] != alleles.str[2:])


@staticmethod
def is_valid_single_allele(alleles: Series) -> Series:
    return alleles.str.fullmatch(r'[ACGT]')
```

- **`@staticmethod`**: the check needs only `alleles`, nothing from the step itself, so it takes no `self`.
- **`is_valid_allele_pair`**: True where `alleles` is exactly a DNA letter, a slash and a DNA letter (`fullmatch(r'[ACGT]/[ACGT]')`), **and** the two letters differ, so `G/G` is not valid.
- **`is_valid_single_allele`**: True where `alleles` is exactly one DNA letter, as for the SNP `G` where every variety is the same.

## 4. What comes out

The same 44,736 SNPs × 130 columns, every genotype now a category:

```
rs#                alleles chrom pos    GBS001       GBS002
SCM002812.1_12419  G/A     1     12419  both common  both common
SCM002812.1_13303  C/T     1     13303  mixed        both common
…
```

It goes to the next step, [drop unusable SNPs](drop-unusable-snps.md).
