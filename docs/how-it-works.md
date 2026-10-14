# How the application works

A trace of the application from each command down to the code that does the work, with what the data looks like at every stage. Update this file whenever a stage is added or changed; the [log](#log) at the end records what changed and when.

For setup and running, see the [README](../README.md). For the dataset itself, see [data-format.md](data-format.md).

## 1. The big picture

The project answers three questions from the DNA of 126 chile pepper varieties (see [project-goal.md](project-goal.md) for all three in simple terms, and [objective-1-relatedness.md](objective-1-relatedness.md) for the first). The application is a pipeline: each stage takes the result of the one before it.

```
workbook (.xlsx)
   │  uv run chile-pepper convert
   ▼
phenotypes.csv, genotypes.csv            exact copies of sheets S1 and S2
   │  uv run chile-pepper analyze
   ▼
load ──► preprocess genotypes ──► Objective 1 ──► Objective 2 ──► Objective 3
 ✅         ✅ steps 1–4                 ⏳             ⏳              ⏳
            → preprocessed_genotypes.csv
```

✅ built · ⏳ planned

| Stage | Status | Where |
|---|---|---|
| Convert the workbook to CSV | ✅ | `parser/`, command `convert` |
| Load the CSV files | ✅ | `datasets/`, command `analyze` |
| Preprocess the genotypes | ✅ steps 1–4, run and saved by `analyze`; ⏳ rare SNPs, transpose | `preprocessor/`, command `analyze` |
| Objective 1: relatedness | ⏳ | |
| Objective 2: predict carotene | ⏳ | |
| Objective 3: important SNPs | ⏳ | |

## 2. Where things live

```
src/chile_pepper/
├── config.py                  settings from .env (paths)
├── cli/                       the terminal commands; the only code that reads config
│   ├── main.py                the `chile-pepper` app and its commands
│   ├── settings.py            a missing workbook becomes a plain message
│   └── commands/
│       ├── convert.py         Convert
│       └── analyze.py         Analyze
├── datasets/                  reading and writing files, shared by every stage
│   ├── dataset.py             Dataset: the file names
│   ├── loader.py              DatasetLoader, Datasets
│   └── csv_writer.py          CsvWriter
├── parser/                    stage: workbook → CSV files
│   ├── sheets/                one reader per sheet
│   └── excel_parser.py        ExcelParser
└── preprocessor/              stage: genotype table → numbers
    ├── genotype_category.py   GenotypeCategory
    ├── snp_columns.py         SNP_COLUMNS
    ├── genotype_preprocessor.py
    └── steps/                 one class per step
```

## 3. Configuration

```
.env                          RAW_DATA_FILE, PROCESSED_DATA_DIR
  │
  ▼
config.py                     reads .env once; expands ~; makes relative paths start at the project folder
  │
  ▼
cli/                          reads config and passes the paths down as arguments
  │
  ▼
parser/, datasets/, …         never read config: they work with whatever paths they are given
```

| Setting | Default | Used by |
|---|---|---|
| `RAW_DATA_FILE` | `storage/data/raw/Supplementary_file_Revised.xlsx` | `convert` |
| `PROCESSED_DATA_DIR` | `storage/data/processed` | `convert` (writes), `analyze` (reads, and writes `preprocessed_genotypes.csv`) |

Tests never use your `.env`: `tests/conftest.py` points every setting at `tests/fixtures/` or a temporary folder.

## 4. Trace: `uv run chile-pepper convert`

Copies each sheet of the workbook into its own CSV file, exactly as stored.

```
cli/main.py            convert()
  │                      the_workbook()              cli/settings.py: config.RAW_DATA_FILE, or "No workbook at …" and exit 1
  │                      config.PROCESSED_DATA_DIR
  ▼
cli/commands/convert.py  Convert(workbook, folder, force).run()
  │                      asks before replacing existing files, unless --force
  ▼
parser/excel_parser.py   ExcelParser(CsvWriter(folder)).parse(workbook)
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

The one command that runs the analysis. It grows as stages are added; today it loads the CSV files, preprocesses the genotypes and saves the result.

```
cli/main.py              analyze()
  │                      config.PROCESSED_DATA_DIR
  ▼
cli/commands/analyze.py  Analyze(folder).run()
  │                      run() calls each stage in order: _load(), then _preprocess()
  ├──► datasets/loader.py              DatasetLoader(folder).load_all()
  │                                    → Datasets(phenotypes=…, genotypes=…)
  │                                    every value as text; a missing file → "… not found; run `uv run chile-pepper convert`"
  ├──► preprocessor/genotype_preprocessor.py   GenotypePreprocessor().run(datasets.genotypes)
  │                                    → the genotypes as numbers (section 6)
  ▼
datasets/csv_writer.py   CsvWriter.write("preprocessed_genotypes.csv", preprocessed)
                         → PROCESSED_DATA_DIR/preprocessed_genotypes.csv, replaced on every run
```

Output:

```
loading
  phenotypes.csv      126 rows × 5 columns
  genotypes.csv     44736 rows × 137 columns
preprocessing genotypes
  preprocessed_genotypes.csv  42752 SNPs × 130 columns
```

`preprocessed_genotypes.csv` has one row per SNP: `rs#`, `alleles`, `chrom`, `pos`, then one column per variety holding 2, 1 or 0. Load it with `pd.read_csv(path, encoding="utf-8-sig")` to get the numbers back as numbers.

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
EncodeGenotypes({
    GenotypeCategory.BOTH_COMMON: 2,
    GenotypeCategory.BOTH_RARE: 1,
    GenotypeCategory.MIXED: 0,
})
```

The group's choice for now; it may become counting, `{BOTH_COMMON: 2, BOTH_RARE: 0, MIXED: 1}`. See [genotype-encoding.md](genotype-encoding.md).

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

4. EncodeGenotypes                        both common 2, both rare 1, mixed 0
rs#     alleles chrom pos  GBS001  GBS002  GBS003
S_2     C/T     1     20   1       0       2
```

## 7. Design rules

These hold everywhere; new code should follow them.

1. **Only `cli/` reads `config`.** Everything else is given its paths and tables as arguments.
2. **Nothing changes what it is given.** Functions and steps return new values; no input is modified. Every step has a "the table it is given is not changed" test.
3. **Stages never import each other.** They share only `datasets/`.
4. **Files are written through `CsvWriter`, which only takes a file name.** It knows nothing about `Dataset`: the parser passes `Dataset.X.value` for the pipeline files (the ones `DatasetLoader` reads back), and anything else, such as a notebook's quick look or a result for the report, passes its own name; `.csv` is added if it is missing. Pass `keep_index=True` when the row labels matter, e.g. variety IDs. Stages return their results rather than saving them; the command that runs them decides what is written (the parser for the converted files, `analyze` for `preprocessed_genotypes.csv`).
5. **Names come from one place.** File names from `Dataset`, genotype categories from `GenotypeCategory`, SNP columns from `SNP_COLUMNS`. Both enums are plain `Enum`s: use `.value` where the text is needed (e.g. `folder / Dataset.GENOTYPES.value`).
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

**Add a stage to `analyze`**

1. Build the stage in its own package (e.g. `relatedness/`), taking tables and returning results.
2. Call it from `Analyze.run()` after the stage before it, and print what it did.
3. Add a test to `tests/cli/commands/test_analyze.py`, and update sections 1 and 5 of this file.

## Log

| Date | Change |
|---|---|
| 2026-09-26 | `convert`: the workbook to exact CSV copies |
| 2026-09-27 | `Dataset`, `DatasetLoader`; `analyze` loads the CSV files; preprocessor steps 1–4 |
| 2026-09-28 | `CsvWriter` moved to `datasets/`; takes a file name instead of a `Dataset`, and can keep the index |
| 2026-10-12 | `analyze` preprocesses the genotypes and saves them to `preprocessed_genotypes.csv` |
