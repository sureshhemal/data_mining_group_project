# Data format

What is in the dataset, what every column means, and how the two sheets connect.
See the [README](../README.md) for setting up and running the project.

> The numbers in the examples below are illustrative. The dataset is used with permission from the NMSU Chile Pepper Breeding and Genetics Program and is never committed, so neither are its values.

## The workbook

`Supplementary_file_Revised.xlsx` has two sheets that describe the same 126 chile pepper varieties from two sides:

| Sheet | One row per | Holds | Size |
|---|---|---|---|
| `S1` | variety | carotenoid content measured in the fruit | 126 rows × 5 columns |
| `S2` | SNP (a position in the genome) | each variety's DNA letters at that position | 44,736 rows × 137 columns |

Both sheets have the same layout:

- **Row 1** is a title, e.g. *"Supplementary Table 2. SNP markers used for GWAS."*
- **Row 2** holds the column headers.
- **Row 3 onwards** is the data.

Carotenoids were measured by chromatography and spectrometry (MetWare Bio).

## Sheet `S1`: carotenoid content

Each row is **one variety** and what was measured in its fruit.

| Column | Example | Meaning |
|---|---|---|
| `GBS ids` | `GBS001` | The variety's ID. It joins the two sheets (see [How the sheets connect](#how-the-sheets-connect)). Sorted, but not consecutive: `GBS008` is followed by `GBS010`. |
| `Name` | `NuMex Big Jim` | The variety's name. Three are breeding-line numbers stored as numbers (`GBS299`–`GBS301`, e.g. `10548`). They are labels, not quantities. |
| `Capsanthin` | `250.5` | Capsanthin, the red pigment. The most abundant of the three, by far. |
| `α-carotene` | `1.2` | Alpha-carotene. Strongly skewed: most values are small, a few are very large. |
| `β-carotene` | `20.3` | Beta-carotene, which the body turns into vitamin A. |

- Every cell is filled; nothing is missing.
- The **units are not stated** in the workbook. Confirm them with the NMSU program before labelling any axis.
- The proposal's target, *total carotene*, is not a column. The NMSU Pepper Breeding Program advised against adding the carotenoids into one total, so the analysis no longer uses this sheet's measurements (see [why the goal changed](../README.md#why-the-goal-changed)).

## Sheet `S2`: SNP genotypes

Each row is **one SNP**: a single position in the pepper genome where varieties can carry different DNA letters. Across the row are the letters each of the 126 varieties has there.

The sheet uses the standard **HapMap** layout that genetics tools such as TASSEL export: 11 fixed columns describing the SNP, then one column per variety.

| Column | Example | Meaning |
|---|---|---|
| `rs#` | `SCM002812.1_12419` | The SNP's ID, unique per row (see [The SNP ID](#the-snp-id)). "rs" stands for *reference SNP*; the HapMap layout names the ID column `rs#` whatever the IDs look like. |
| `alleles` | `G/A` | The two letters found at this position. **The first is always the more common one** among these 126 varieties. |
| `chrom` | `1` | The chromosome, 1 to 12. |
| `pos` | `12419` | The position on that chromosome, counted in DNA letters. |
| `strand` | `+` | Which strand of the DNA was read. Always `+`. |
| `assembly#`, `center`, `protLSID`, `assayLSID`, `panelLSID`, `QCcode` | `NA` | Unused fields of the HapMap layout. Always the text `NA`. |
| `GBS001` … `GBS935` | `AG` | **The genotype of each variety** at this SNP (see [Genotype values](#genotype-values)). 126 columns, in the same order as the rows of `S1`. |

- Rows are sorted by `chrom`, then `pos`.
- To the right of `GBS935` are 7 blank columns with no header and no values. They are part of the sheet's formatting, not data.

### The SNP ID

The ID is built from where the SNP sits:

```
SCM002812.1 _ 12419
└────┬────┘   └─┬─┘
chromosome     position
```

The prefix is the reference genome's identifier for the chromosome, with its version after the dot. It always agrees with `chrom`, and the number after `_` always equals `pos`:

| Prefix | `chrom` | SNPs | Chromosome length (DNA letters) |
|---|---|---|---|
| `SCM002812.1` | 1 | 4,812 | 301,019,445 |
| `SCM002813.1` | 2 | 4,322 | 163,962,470 |
| `SCM002814.1` | 3 | 6,033 | 261,510,930 |
| `SCM002815.1` | 4 | 2,977 | 215,701,946 |
| `SCM002816.1` | 5 | 2,801 | 217,274,494 |
| `SCM002817.1` | 6 | 4,227 | 219,521,584 |
| `SCM002818.1` | 7 | 2,882 | 222,112,641 |
| `SCM002819.1` | 8 | 3,900 | 153,299,543 |
| `SCM002820.1` | 9 | 3,169 | 238,794,889 |
| `SCM002821.1` | 10 | 3,169 | 205,736,368 |
| `SCM002822.1` | 11 | 2,856 | 220,335,243 |
| `SCM002823.1` | 12 | 3,588 | 229,934,170 |

Every SNP's `pos` is within its chromosome's length.

#### The reference genome

A pepper plant has 12 chromosomes. The positions are counted on a **reference genome**: the DNA of one pepper variety, fully sequenced and published as the standard map. Each variety's DNA was lined up against that map, so position 12,419 on chromosome 1 is the same place in all 126 varieties. That is what makes their genotypes comparable SNP by SNP.

The reference here is ***Capsicum annuum* cultivar Zunla-1**. Each of its chromosomes is a record in [GenBank](https://www.ncbi.nlm.nih.gov/genbank/), the public DNA sequence database: `CM002812.1` is [chromosome 1](https://www.ncbi.nlm.nih.gov/nuccore/CM002812.1), through `CM002823.1` for chromosome 12. The lengths in the table above come from those records.

The `S` in front is not part of the GenBank ID. Genotyping pipelines such as TASSEL's name each SNP `S` + chromosome name + `_` + position, which is the pattern every ID here follows.

#### How to read an `rs#`

1. **Split it at the `_`.**
2. **Look up the part before it** in the table above to get the chromosome.
3. **Read the part after it** as the position on that chromosome, counted in DNA letters.

Take `SCM002812.1_12419`, the first SNP in the sheet:

| Part | Value | Meaning | Same as |
|---|---|---|---|
| `S` | prefix | Added by the genotyping software to every SNP name | |
| `CM002812` | sequence ID | GenBank's ID for the DNA sequence of chromosome 1 of the reference genome | `chrom` = `1` |
| `.1` | version | The first version of that sequence. A corrected sequence would get `.2`, and its positions could shift. | |
| `_` | separator | Joins the chromosome to the position | |
| `12419` | position | The 12,419th DNA letter along chromosome 1 | `pos` = `12419` |

So `SCM002812.1_12419` reads as **"chromosome 1, position 12,419"**.

Another one: `SCM002822.1_200461084` is `SCM002822.1` → chromosome 11, then `200461084` → position 200,461,084. It is the SNP whose `alleles` is just `G`.

**The position is only meaningful with its chromosome.** Every chromosome counts from its own beginning, so all twelve have a position 12,419 (in this data, only chromosome 1 has a SNP there). The chromosomes are long: the SNPs here reach position 300,980,201 on chromosome 1, so 12,419 is right at its start.

**IDs with the same prefix and close positions are neighbours in the DNA.** `SCM002812.1_13303` and `SCM002812.1_13318` are 15 letters apart. Neighbouring SNPs tend to be inherited together, so they often carry the same information. That matters when ranking important SNPs, because a model may split the credit between neighbours.

### Genotype values

Every plant carries two copies of each chromosome, so each genotype is **two letters**, one per copy:

| Value | Name | Meaning | Share of cells |
|---|---|---|---|
| `GG`, `AA`, `CC`, `TT` | homozygous | Both copies carry the same letter | 95.6% |
| `AG`, `CT`, `AT`, `GT`, `AC`, `GC` | heterozygous | The copies carry different letters | 3.8% |
| `NN` | missing | Sequencing could not read this position | 0.5% (30,099 cells) |

Rules that hold in every cell:

- Both letters are always one of that SNP's `alleles`. A `G/A` SNP only ever shows `GG`, `AG`, `AA` or `NN`.
- A genotype is either fully read or fully missing: there is never a half, such as `AN`.
- **The letter order of a heterozygote says nothing.** It is alphabetical (`AG`, `CT`), except C with G, which is always written `GC`. To compare genotypes, count the letters; never compare the strings.

One SNP, `SCM002822.1_200461084`, has `alleles` of just `G`: every variety is `GG`, so no variety differs there and it carries no information.

## How the sheets connect

### Varieties: `GBS ids` in `S1` ↔ column headers in `S2`

The same ID names a **row** in `S1` and a **column** in `S2`:

**`S1`**

| GBS ids | Name | … | β-carotene |
|---|---|---|---|
| GBS001 | NuMex Big Jim | | 20.3 |
| GBS002 | Sandia | | 18.1 |

**`S2`**

| rs# | alleles | … | GBS001 | GBS002 |
|---|---|---|---|---|
| SCM002812.1_12419 | G/A | | GG | AG |
| SCM002812.1_13303 | C/T | | CT | CC |

To put a variety's DNA next to its carotenoids, flip `S2` so each variety is a row, then match rows **by ID**:

| GBS id | Name | SCM002812.1_12419 | SCM002812.1_13303 | … | β-carotene |
|---|---|---|---|---|---|
| GBS001 | NuMex Big Jim | GG | CT | | 20.3 |
| GBS002 | Sandia | AG | CC | | 18.1 |

This is the table the models learn from: the SNP columns are the inputs, a carotenoid column is the output. Both sheets list the 126 varieties in the same order, but always match by ID: matching by position would silently pair the wrong DNA with the wrong measurements if either table were ever reordered.

### SNPs: `rs#` ↔ `chrom` + `pos`

`rs#` repeats `chrom` and `pos` in one label (see [The SNP ID](#the-snp-id)). Once `S2` is flipped, the `rs#` values become the column names, so a result such as "the most important SNP" is reported as an ID, and the ID alone gives its chromosome and position.

### Letters: `alleles` ↔ the genotype cells

`alleles` lists which two letters a SNP can have, most common first. It is what turns genotype letters into the numbers models need, by counting copies of the second (less common) letter:

| For a `G/A` SNP | `GG` | `AG` | `AA` | `NN` |
|---|---|---|---|---|
| copies of `A` | 0 | 1 | 2 | missing |

### As a database

The same data as related tables:

```
variety (126)  1 ──── * genotype (5,636,736) * ──── 1  snp (44,736)  * ──── 1  chromosome (12)
   │ 1                 gbs_id, snp_id, call                chromosome, position,
   │ 1                                                     major, minor allele
carotenoid (126)
```

- **variety ↔ snp** is many-to-many. Each genotype is one variety at one SNP, one cell of the `S2` grid.
- **variety → carotenoid** is one-to-one: the measurements in `S1`.
- **chromosome → snp** is one-to-many: the prefix of `rs#`.

## The CSV copies

`uv run chile-pepper convert` copies each sheet into its own file in `PROCESSED_DATA_DIR`:

| Sheet | File |
|---|---|
| `S1` | `phenotypes.csv` |
| `S2` | `genotypes.csv` |

The files are **exact copies**: every header and value as Excel stores it. Nothing is renamed, dropped or converted. `NA` and `NN` stay text, and a name stored as a number stays a number. Only the title row and the blank columns past the last header are left out, as they are layout, not data. The files are UTF-8 with a byte order mark, so Excel shows `α-carotene` correctly.

When reading them with pandas, keep the text as written:

```python
pd.read_csv(path, keep_default_na=False, dtype={'Name': str})
```

- `keep_default_na=False` stops pandas turning the text `NA` into missing values.
- `dtype={"Name": str}` keeps names such as `10548` as text.
