# How the application works

A trace of the application from each command down to the code that does the work, with what the data looks like at every stage. Update this file whenever a stage is added or changed; the [log](#log) at the end records what changed and when.

For setup and running, see the [README](../README.md). For the dataset itself, see [data-format.md](data-format.md).

## 1. The big picture

The project answers three questions from the DNA of 126 chile pepper varieties (see [project-goal.md](project-goal.md) for all three in simple terms, and [objective-1-relatedness.md](objective-1-relatedness.md) for the first). The application is a pipeline: each stage takes the result of the one before it.

```
workbook (.xlsx)
   │  uv run chile-pepper convert
   ▼
phenotypes.csv, genotypes.csv          exact copies of sheets S1 and S2
   │  uv run chile-pepper analyze
   ▼
load ──► preprocess genotypes ──► IBS similarity ──► clustering/PCA
 ✅              ✅                      ✅                 ⏳
                 │                       │
                 ▼                       ▼
     preprocessed_genotypes.csv   ibs_similarity.csv
       42,752 SNPs × 130 columns    126 × 126 matrix

Objective 2: prediction ⏳
Objective 3: important SNPs ⏳
```

✅ built · ⏳ planned

| Stage | Status | Where |
|---|---|---|
| Convert the workbook to CSV | ✅ | `parser/`, command `convert` |
| Load the CSV files | ✅ | `datasets/`, command `analyze` |
| Preprocess the genotypes | ✅ steps 1–4, run and saved by `analyze`; ⏳ rare SNPs and transpose | `preprocessor/`, command `analyze` |
| Objective 1: relatedness | ✅ IBS similarity matrix; ⏳ clustering and PCA | `relatedness/`, command `analyze` |
| Objective 2: predict carotene | ⏳ | |
| Objective 3: important SNPs | ⏳ | |

## 2. Where things live

```
src/chile_pepper/
├── config.py                  settings from .env (paths)
├── calculation.py             Calculation: run() a calculation, then get() its result
├── cli/                       the terminal commands
│   ├── main.py                the `chile-pepper` app and its commands
│   ├── settings.py            a missing workbook becomes a plain message
│   ├── commands/              one class per command
│   │   ├── convert.py         Convert
│   │   └── analyze.py         Analyze: load, then each part of the pipeline in order
│   └── pipeline/              one class per part of analyze: runs its calculations, saves and returns the result
│       ├── preprocessing.py   Preprocessing: the genotypes as numbers
│       └── relatedness.py     Relatedness: Objective 1
├── datasets/                  reading and writing files, shared by every stage
│   ├── dataset.py             Dataset: the converted files' names
│   ├── output.py              Output: the names of the files analyze writes
│   ├── loader.py              DatasetLoader, Datasets
│   ├── csv_writer.py          CsvWriter
│   ├── output_saver.py        OutputSaver: writes an Output and prints its size and where it went
│   ├── savable.py             Savable: save() writes get() to the file of its output
│   └── snp_columns.py         SNP_COLUMNS: the SNP detail columns; every other column is a variety
├── parser/                    stage: workbook → CSV files
│   ├── sheets/                one reader per sheet
│   └── excel_parser.py        ExcelParser
├── preprocessor/              stage: genotype table → numbers
│   ├── genotype_category.py   GenotypeCategory
│   ├── genotype_preprocessor.py
│   └── steps/                 one class per step
└── relatedness/               stage: genetic similarity analysis
    ├── __init__.py
    └── ibs_similarity.py      IbsSimilarity: pairwise IBS similarity
```

## 3. Configuration

```
.env                          RAW_DATA_FILE, PROCESSED_DATA_DIR
  │
  ▼
config.py                     reads .env once; expands ~; makes relative paths start at the project folder
  │
  ▼
cli/settings.py               RAW_DATA_FILE: checks the workbook exists, for convert
datasets/                     PROCESSED_DATA_DIR: CsvWriter and DatasetLoader read it when they are created
```

| Setting | Default | Used by |
|---|---|---|
| `RAW_DATA_FILE` | `storage/data/raw/Supplementary_file_Revised.xlsx` | `convert` |
| `PROCESSED_DATA_DIR` | `storage/data/processed` | `convert` (writes), `analyze` (reads, and writes `preprocessed_genotypes.csv` and `ibs_similarity.csv`) |

Tests never use your `.env`: `tests/conftest.py` points every setting at `tests/fixtures/` or a temporary folder.

## 4. Trace: `uv run chile-pepper convert`

Copies each sheet of the workbook into its own CSV file, exactly as stored.

```
cli/main.py            convert()
  │                      the_workbook()              cli/settings.py: config.RAW_DATA_FILE, or "No workbook at …" and exit 1
  ▼
cli/commands/convert.py  Convert(workbook, force).run()
  │                      asks before replacing existing files, unless --force
  ▼
parser/excel_parser.py   ExcelParser(CsvWriter()).parse(workbook)
  │                      for each reader in readers:
  ├──► parser/sheets/phenotype_sheet_reader.py   PhenotypeSheetReader.read()  sheet S1
  ├──► parser/sheets/genotype_sheet_reader.py    GenotypeSheetReader.read()   sheet S2
  │         both use SheetReader.read(): header on row 2, every value as stored,
  │         NA/NN stay text, nothing renamed
  ▼
datasets/csv_writer.py   CsvWriter.write(Dataset.X.value, table)
                         → PROCESSED_DATA_DIR/<Dataset.X.value>, UTF-8 with a byte order mark
```

Output:

```
converting Supplementary_file_Revised.xlsx
  phenotypes.csv      126 rows
  genotypes.csv     44736 rows
```

## 5. Trace: `uv run chile-pepper analyze`

The one command that runs the analysis. It grows as stages are added; today it loads the CSV files, preprocesses the genotypes and saves them, then calculates pairwise IBS similarity and saves the matrix.

```
cli/main.py              analyze()
  ▼
cli/commands/analyze.py  Analyze().run()
  │                      run() calls _load(), then each part of cli/pipeline/ in order
  ▼
datasets/loader.py       DatasetLoader().load_all()
  │                      → Datasets(phenotypes=…, genotypes=…)
  │                      every value as text; a missing file → "… not found; run `uv run chile-pepper convert`"
  ▼
cli/pipeline/            Preprocessing().run(datasets.genotypes)
  preprocessing.py       the genotypes as numbers, for every part after it
  ▼
preprocessor/            GenotypePreprocessor().run(genotypes)
  │                      removes unused columns and unusable SNPs
  │                      categorizes and encodes genotypes (section 6)
  │                      44,736 SNPs → 42,752 SNPs
  ▼
datasets/output_saver.py OutputSaver.save(Output.PREPROCESSED_GENOTYPES, preprocessed)
  │                      prints the size, CsvWriter.write(), then "saved to …"
  │                      → PROCESSED_DATA_DIR/preprocessed_genotypes.csv
  ▼
cli/pipeline/            Relatedness().run(preprocessed)
  relatedness.py         Objective 1: runs its calculations in order
  ▼
relatedness/             IbsSimilarity().run(preprocessed).save().get()
  │                      uses preprocessed allele-copy counts directly
  │                      calculates pairwise IBS similarity
  │                      keeps a 126 × 126 DataFrame, rows labeled `GBS id`, until get()
  ▼
datasets/savable.py      Savable.save(): OutputSaver().save(Output.IBS_SIMILARITY, result, keep_index=True)
  │                      get() returns the matrix to Relatedness
                         → PROCESSED_DATA_DIR/ibs_similarity.csv
```

Output:

```
loading
  phenotypes.csv      126 rows × 5 columns
  genotypes.csv     44736 rows × 137 columns
preprocessing genotypes
  preprocessed_genotypes.csv  42752 rows × 130 columns
  saved to <PROCESSED_DATA_DIR>/preprocessed_genotypes.csv
calculating IBS similarity
  ibs_similarity.csv    126 rows × 126 columns
  saved to <PROCESSED_DATA_DIR>/ibs_similarity.csv
```

Both files are replaced on every run.

- `preprocessed_genotypes.csv` has one row per SNP: `rs#`, `alleles`, `chrom`, `pos`, then one column per variety holding 2, 1 or 0. Load it with `pd.read_csv(path, encoding="utf-8-sig")` to get the numbers back as numbers.
- `ibs_similarity.csv` has one row and one column per variety; the row labels are in the `GBS id` column.

**Next for `analyze`:** print what each preprocessing step dropped.

## 6. Preprocessing the genotypes

`GenotypePreprocessor.run(genotypes)` passes the table through each step in `GenotypePreprocessor.steps`, each step receiving what the one before it returned. The preprocessor saves nothing: it returns the result, and `analyze` writes it to `preprocessed_genotypes.csv`.

| # | Step | Does | Real data |
|---|---|---|---|
| 1 | `DropUnusedColumns` | drops `strand` and the six always-`NA` HapMap columns | 44,736 × 137 → 44,736 × 130 |
| 2 | `CategorizeGenotypes` | turns every genotype into a `GenotypeCategory`, judged by its SNP's `alleles` | 44,736 × 130 |
| 3 | `DropUnusableSnps` | drops SNPs with any `MISSING` or `INVALID` genotype; stops if none are left | 42,752 × 130 |
| 4 | `EncodeGenotypes` | turns categories into numbers (`int8`) | 42,752 × 130 |
| ⏳ | rare SNPs | drop SNPs with MAF < 5% (design not agreed yet) | about 35,044 |
| ⏳ | transpose | one row per variety; SNP details set aside | 126 × SNPs |

### The categories (`GenotypeCategory`)

For a SNP with `alleles` `G/A` (G more common):

| Genotype | Category |
|---|---|
| `GG` | `BOTH_COMMON` |
| `AA` | `BOTH_RARE` |
| `AG` or `GA` | `MIXED` |
| `NN` | `MISSING` |
| anything else, or any genotype of a SNP with bad `alleles` | `INVALID` |

### The encoding

Set in `GenotypePreprocessor.steps`:

```python
EncodeGenotypes(
    {
        GenotypeCategory.BOTH_COMMON: 2,
        GenotypeCategory.BOTH_RARE: 0,
        GenotypeCategory.MIXED: 1,
    }
)
```

The preprocessor uses allele-copy counting, where each genotype is represented by the number of copies of the common allele. This encoding preserves genetic differences between homozygous and heterozygous genotypes and can be used directly for IBS similarity calculations. See genotype-encoding.md.


### Using the preprocessed genotypes for IBS similarity

The `analyze` command now runs the existing four preprocessing steps before calculating genetic similarity. On the real dataset, preprocessing reduces the number of SNPs from 44,736 to 42,752 while retaining all 126 varieties.

The preprocessor counts copies of the common allele (see [The encoding](#the-encoding)):

| Category | Encoded value |
|---|---|
| `BOTH_COMMON` | 2 |
| `BOTH_RARE` | 0 |
| `MIXED` | 1 |

`IbsSimilarity` uses the numerical genotype values produced by GenotypePreprocessor directly. All genotype encoding takes place during preprocessing, while the IBS class is responsible only for calculating pairwise genetic similarity.

For each pair of varieties, IBS similarity is calculated as:

$$
IBS(A,B) = 1 - \frac{\sum_{k=1}^{m} |A_k - B_k|}{2m}
$$

Here, `m` is the number of retained SNPs, and `A_k` and `B_k` are the allele-copy counts for the two varieties at SNP `k`.

The current analysis uses all 42,752 retained SNPs without applying minor allele frequency (MAF) filtering. Transposition is also unnecessary for IBS because the calculation directly compares the existing GBS sample columns.

The result is a 126 × 126 similarity matrix, with values between 0 and 1. A value of 1 represents identical genotypes across the retained SNPs.


### Two SNPs through every step

Made-up values, three varieties:

```
genotypes.csv (as loaded: all text)
rs#     alleles chrom pos strand assembly# … QCcode  GBS001 GBS002 GBS003
S_1     G/A     1     10  +      NA        … NA      GG     AG     NN
S_2     C/T     1     20  +      NA        … NA      TT     CT     CC

1. DropUnusedColumns
rs#     alleles chrom pos  GBS001 GBS002 GBS003
S_1     G/A     1     10   GG     AG     NN
S_2     C/T     1     20   TT     CT     CC

2. CategorizeGenotypes
rs#     alleles chrom pos  GBS001       GBS002  GBS003
S_1     G/A     1     10   both common  mixed   missing
S_2     C/T     1     20   both rare    mixed   both common

3. DropUnusableSnps                       S_1 has a missing genotype
rs#     alleles chrom pos  GBS001       GBS002  GBS003
S_2     C/T     1     20   both rare    mixed   both common

4. EncodeGenotypes                        both common 2, mixed 1, both rare 0
rs#     alleles chrom pos  GBS001  GBS002  GBS003
S_2     C/T     1     20   0       1       2
```

## 7. Design rules

These hold everywhere; new code should follow them.

1. **Paths come from `config`, not from arguments.** `CsvWriter` and `DatasetLoader` use `config.PROCESSED_DATA_DIR`, and `cli/settings.py` checks `config.RAW_DATA_FILE`. Read a setting as `config.X` when it is needed, never `from chile_pepper.config import X`: the tests point every setting at a temporary folder by reloading `config`, which a copied value would miss.
2. **Nothing changes what it is given.** Functions and steps return new values; no input is modified. Every step has a "the table it is given is not changed" test.
3. **Stages never import each other.** They share only `datasets/` and `calculation.py`.
4. **Separate calculations from file writing.** Stages such as `GenotypePreprocessor` and `IbsSimilarity` return their results from `run()` without writing files; `cli/` decides what is written and when: the parser for the converted files, and for `analyze`, each part of the pipeline in `cli/pipeline/`, all through `OutputSaver`. Calculating and saving are two separate pieces. A calculation extends `Calculation`: its `run()` keeps the result in `self._result` and returns `self`, and `get()` returns the result. A calculation whose result is saved also lists `Savable`, after `Calculation` (`class IbsSimilarity(Calculation, Savable)`), and names its `output`; `save()` writes `get()` to that file and returns `self`. So the pipeline writes `IbsSimilarity().run(genotypes).save().get()`, and leaving out `save()` gets the result without writing a file. Files are written through `CsvWriter`, which only takes a file name and knows nothing about `Dataset`: the parser passes `Dataset.X.value` for the pipeline files (the ones `DatasetLoader` reads back), and anything else, such as a result for the report, passes its own name; `.csv` is added if it is missing. Pass `keep_index=True` when the row labels matter, e.g. variety IDs. Figures may be saved by commands or notebooks.
5. **Names come from one place.** File names from `Dataset` for the converted files and `Output` for what `analyze` writes (`Output` is separate because `DatasetLoader.load_all()` loads every `Dataset`), genotype categories from `GenotypeCategory`, SNP columns from `SNP_COLUMNS`, which is also how every stage tells the variety columns apart (every column not in it). The enums are plain `Enum`s: use `.value` where the text is needed (e.g. `config.PROCESSED_DATA_DIR / Dataset.GENOTYPES.value`).
6. **Bad data is marked, not fatal.** Invalid genotypes become `INVALID` and are dropped; the run stops only for problems that mean the wrong file (e.g. no SNP left).
7. **Tests mirror `src/`**, one folder per package.

## 8. How to extend

**Add a preprocessing step**

1. Create `preprocessor/steps/<name>.py` with a class extending `Step`: a `name`, and `apply(table) → table` that returns a new table.
2. Add it to `GenotypePreprocessor.steps` in the right place.
3. Add `tests/preprocessor/steps/test_<name>.py`, including "the table it is given is not changed", and update `test_the_steps_in_order`.
4. Update section 6 of this file.

**Add a dataset (a new converted file)**

1. Add a member to `Dataset`, e.g. `MARKERS = "markers.csv"`.
2. Add a matching attribute to `Datasets` and to `load_all()`. A test fails if one is missing.
3. Write it from the parser with a new sheet reader.

**Add a calculation to a part of the pipeline** (e.g. clustering for Objective 1)

1. Build the calculation in the objective's package (e.g. `relatedness/`) as a `Calculation`: make `run()` keep its result in `self._result` and return `self`. If its result is saved, list `Savable` after `Calculation` and set `output` to its file (name it in `Output` first).
2. Add a method to its class (e.g. `Relatedness` in `cli/pipeline/relatedness.py`) that says what it is doing, runs the calculation and saves it, e.g. `return X().run(table).save().get()`. Call the method from the class's `run()`.
3. Add a test to its test file (e.g. `tests/cli/pipeline/test_relatedness.py`), and update sections 1 and 5 of this file.

**Add an objective** (e.g. Objective 2, predicting carotene)

1. Put its calculations in their own package (e.g. `prediction/`), as above.
2. Add `cli/pipeline/<name>.py` with a class like `Relatedness`: its `run()` takes the tables it needs, runs its calculations in order and returns its result.
3. Call it from `Analyze.run()`, after the parts it depends on, passing it their results.
4. Add `tests/cli/pipeline/test_<name>.py`, and update sections 1, 2 and 5 of this file.

## Log

| Date | Change |
|---|---|
| 2026-09-26 | `convert`: the workbook to exact CSV copies |
| 2026-09-27 | `Dataset`, `DatasetLoader`; `analyze` loads the CSV files; preprocessor steps 1–4 |
| 2026-09-28 | `CsvWriter` moved to `datasets/`; takes a file name instead of a `Dataset`, and can keep the index |
| 2026-10-12 | `analyze` preprocesses the genotypes and saves them to `preprocessed_genotypes.csv` |
| 2026-10-14 | `IbsSimilarity` calculates pairwise IBS similarity; `analyze` saves the 126 × 126 matrix as `ibs_similarity.csv` |
| 2026-10-14 | The preprocessor counts copies of the common allele (both common 2, mixed 1, both rare 0); `IbsSimilarity` uses those values directly |
| 2026-10-14 | `ruff` checks and formats the code; every pull request runs it |
| 2026-10-14 | `cli/pipeline/`: one class per part of `analyze`, `Preprocessing` and `Relatedness` so far; `Analyze` loads, then calls them in order; `OutputSaver` saves for all of them |
| 2026-10-22 | No class takes a folder any more: `CsvWriter` and `DatasetLoader` read `config.PROCESSED_DATA_DIR` themselves |
| 2026-10-22 | `OutputSaver` moved to `datasets/`; `Calculation` (`run()`, `get()`) and `Savable` (`output`, `save()`), so `X().run(...).save().get()` calculates, saves to its `output` and gives the result; `IbsSimilarity` is the first; nothing passes an `OutputSaver` around any more |
