# Genotype encoding: two options compared

How the genotype letters become numbers, the two options the group has discussed, and what each one does to the genetic distances used in Objective 1. Everything is shown on a small example that can be checked by hand.

## 1. What a genotype is

The dataset gives, for each chile pepper variety, its DNA letters at about 44,700 spots (SNPs).

- Every plant carries **two copies** of each chromosome, one from each parent, so each spot has **two letters**: one per copy.
- At each spot only two letters occur across the varieties. The `alleles` column lists them **most common first**. For example, `G/A` means G is the common letter and A the rare one.

So for a `G/A` spot, each variety has one of three genotypes:

| Genotype | Meaning |
|---|---|
| `GG` | both copies have the common letter |
| `AG` | one copy of each (mixed) |
| `AA` | both copies have the rare letter |

## 2. Why the letters need to become numbers

Every method in the project calculates with numbers:

- **Objective 1:** distances between varieties, and PCA
- **Objective 2:** regression models

So each genotype has to become a number, and the choice of number decides what the calculations measure.

## 3. The two options

For a `G/A` spot:

| Genotype | Option 1 | Option 2: counting |
|---|---|---|
| `GG` (both common) | **2** | **2** |
| `AG` (mixed) | **0** | **1** |
| `AA` (both rare) | **1** | **0** |

- **Option 1:** both common → 2, both rare → 1, mixed → 0.
- **Option 2:** the number of copies of the common letter.

Both use the fact that the common letter is listed first. They differ only in where the mixed genotype goes.


### Selected encoding: Option 2

The project now uses **Option 2: counting copies of the common allele** as the standard genotype encoding.

The `GenotypePreprocessor` applies the following mapping:

| Genotype category | Encoded value |
|---|---|
| `BOTH_COMMON` | 2 |
| `MIXED` | 1 |
| `BOTH_RARE` | 0 |

This encoding preserves the number of allele-copy differences between genotypes. A heterozygous genotype differs from either homozygous genotype by one allele copy, while opposite homozygous genotypes differ by two.

The encoded values are used directly by `IbsSimilarity` to calculate genetic similarity. No additional genotype conversion is performed in the relatedness module.

Option 1 is retained in this document for comparison but is no longer used by the main preprocessing pipeline.

## 4. The key difference: how far apart genotypes end up

Distances are built from the gaps between these numbers. Compare each gap with how many letters really differ:

| Pair of genotypes | Letters that really differ | Option 1 gap | Option 2 gap |
|---|---|---|---|
| `GG` vs `AG` | 1 | 2 | 1 |
| `GG` vs `AA` | 2 | 1 | 2 |
| `AG` vs `AA` | 1 | 1 | 1 |

With Option 2, every gap equals the number of letters that differ. With Option 1, the first two rows are swapped.

On a number line:

```
Option 1:   AG ─── AA ─── GG      (0, 1, 2)
Option 2:   AA ─── AG ─── GG      (0, 1, 2)
```

## 5. A worked example

Four made-up peppers and five spots:

| Spot | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `alleles` | `G/A` | `C/T` | `T/C` | `A/G` | `G/A` |

### The genotypes and both encodings

```
Genotypes                       Option 1                       Option 2: counting
     s1 s2 s3 s4 s5                  s1 s2 s3 s4 s5                s1 s2 s3 s4 s5
A    GG CC TT AA GG             A     2  2  2  2  2           A     2  2  2  2  2
B    GG CC TT AA AG             B     2  2  2  2  0           B     2  2  2  2  1
C    AA TT CC GG AA             C     1  1  1  1  1           C     0  0  0  0  0
D    AA TT CC AG AA             D     1  1  1  0  1           D     0  0  0  1  0
```

### The distance between each pair

The distance is the **Manhattan distance**: subtract spot by spot, ignore the sign, and add up. It is then divided by 10 (2 letters × 5 spots), so that 0 means identical.

| Pair | Letters that differ | Option 1 | Option 2: counting |
|---|---|---|---|
| A–B | 1 of 10 | 0+0+0+0+2 = 2 → **0.2** | 0+0+0+0+1 = 1 → **0.1** |
| A–C | 10 of 10 | 1+1+1+1+1 = 5 → **0.5** | 2+2+2+2+2 = 10 → **1.0** |
| A–D | 9 of 10 | 1+1+1+2+1 = 6 → **0.6** | 2+2+2+1+2 = 9 → **0.9** |
| B–C | 9 of 10 | 1+1+1+1+1 = 5 → **0.5** | 2+2+2+2+1 = 9 → **0.9** |
| B–D | 8 of 10 | 1+1+1+2+1 = 6 → **0.6** | 2+2+2+1+1 = 8 → **0.8** |
| C–D | 1 of 10 | 0+0+0+1+0 = 1 → **0.1** | 0+0+0+1+0 = 1 → **0.1** |

### The distance tables

```
         Option 1                            Option 2: counting
       A     B     C     D                   A     B     C     D
A     0    0.2   0.5   0.6            A     0    0.1   1.0   0.9
B    0.2    0    0.5   0.6            B    0.1    0    0.9   0.8
C    0.5   0.5    0    0.1            C    1.0   0.9    0    0.1
D    0.6   0.6   0.1    0             D    0.9   0.8   0.1    0
```

## 6. What the example shows

| | Option 1 | Option 2: counting |
|---|---|---|
| Distance equals the share of letters that differ | no | yes: it matches the "letters that differ" column exactly |
| Completely different peppers (A–C) | 0.5 | 1.0 |
| One letter of difference (A–B) | counts double (0.2) | counts once (0.1) |
| Who is closest to whom | A–B and C–D | A–B and C–D |
| Family tree for this example | the same | the same |

- **Both options agree on who belongs with whom** in this example.
- **Only Option 2 gives distances that mean "how much of the DNA differs".** With Option 1, a complete swap (`GG` → `AA`) counts half, and a single-letter difference (`GG` → `AG`) counts double.

## 7. What this means for the real data

- **Mixed genotypes are rare:** about 4% of cells. Most differences between varieties are complete swaps, which Option 1 measures consistently, but at half scale. So the real family tree may come out much the same under either option. This should be checked on the real data once the preprocessor exists.
- **The choice matters more for methods that treat the numbers as amounts:** the distance matrix, PCA and linear regression. Tree-based models such as Random Forest are less sensitive, because they can separate any one genotype from the others.
- **Option 2 is the standard coding in genetics** (0/1/2 = copies of an allele), so results with it are easier to compare with published work.
