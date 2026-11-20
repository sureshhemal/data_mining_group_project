# Loading

The first step of `analyze`: read the two CSV files that `convert` made from the workbook.

> **In the flow:** [analyzer](../readme.md) · **Next:** [drop unused columns](../preprocessor/drop-unused-columns.md)

## 1. What goes in

The two files `convert` writes to `PROCESSED_DATA_DIR`, exact copies of the workbook's sheets:

| File | Sheet | One row per | Size |
|---|---|---|---|
| `phenotypes.csv` | `S1` | variety | 126 rows × 5 columns |
| `genotypes.csv` | `S2` | SNP | 44,736 rows × 137 columns |

`genotypes.csv` has 11 columns describing each SNP, then one column per variety:

```
rs#                alleles chrom pos   strand assembly# center protLSID assayLSID panelLSID QCcode GBS001 GBS002 …
SCM002812.1_12419  G/A     1     12419 +      NA        NA     NA       NA        NA        NA     GG     GG
SCM002812.1_13303  C/T     1     13303 +      NA        NA     NA       NA        NA        NA     CT     CC
…  (44,736 SNPs, 126 varieties)
```

What every column means is in [data-format.md](../../data-format.md).

## 2. What happens

`DatasetLoader().load_all()` reads each file **as text**, exactly as written. Nothing is converted:

- `pos` stays `'12419'`, not the number 12419.
- `NA` and `NN` stay the text `'NA'` and `'NN'`. They are not turned into "missing" (pandas would do that by default).

Turning text into numbers is the job of the step that needs it: the [preprocessor](../preprocessor/drop-unused-columns.md) for the genotypes.

If a file is not there, `analyze` stops with:

```
phenotypes.csv not found in <PROCESSED_DATA_DIR>; run `uv run chile-pepper convert`
```

## 3. The code, line by line

```python
class DatasetLoader:
    def __init__(self):
        self.folder = config.PROCESSED_DATA_DIR
```

- **`class DatasetLoader`**: reads the converted files. It is not a calculation, so it extends nothing.
- **`__init__`**: keeps the folder to read from. `config.PROCESSED_DATA_DIR` is read when the loader is created, so the tests' temporary folder applies (design rule 1).

```python
def load(self, dataset: Dataset) -> DataFrame:
    path = self.folder / dataset.value
    if not path.is_file():
        raise FileNotFoundError(f'{dataset} not found in {self.folder}; run `uv run chile-pepper convert`')

    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')
```

- **`self.folder / dataset.value`**: the file's path. `self.folder` is `config.PROCESSED_DATA_DIR`, and `dataset.value` is the file name, such as `'genotypes.csv'`.
- **`if not path.is_file(): raise …`**: stops with a plain message instead of a long pandas error. `Analyze` catches it, prints it, and exits.
- **`pd.read_csv(path, …)`** reads the file into a table:
  - `dtype=str`: every value as text.
  - `keep_default_na=False`: do not turn `NA` (and similar words) into "missing".
  - `encoding='utf-8-sig'`: the files start with a byte-order mark so Excel opens them correctly; this reads past it.

```python
def load_all(self) -> Datasets:
    return Datasets(
        phenotypes=self.load(Dataset.PHENOTYPES),
        genotypes=self.load(Dataset.GENOTYPES),
    )
```

- **`load_all()`** loads both files and returns them together, as `datasets.phenotypes` and `datasets.genotypes`.

`Datasets`, defined above `DatasetLoader` in the same file, is what `load_all()` returns:

```python
@dataclass(frozen=True)
class Datasets:
    phenotypes: DataFrame
    genotypes: DataFrame

    def __getitem__(self, dataset: Dataset) -> DataFrame:
        return getattr(self, dataset.name.lower())
```

- **`@dataclass(frozen=True)`**: a plain holder for the two tables, one attribute per `Dataset`. `frozen` means they cannot be swapped out afterwards.
- **`__getitem__`**: `datasets[Dataset.GENOTYPES]` works as well as `datasets.genotypes`, for code that goes through every `Dataset` in turn, as `analyze` does when it prints their sizes.

## 4. What comes out

`Datasets(phenotypes, genotypes)`, both tables as text. `analyze` prints their sizes:

```
loading
  phenotypes.csv      126 rows × 5 columns
  genotypes.csv     44736 rows × 137 columns
```

Nothing is saved. `datasets.genotypes` goes to the next step, [drop unused columns](../preprocessor/drop-unused-columns.md). The phenotypes are not used: the analysis works from the SNPs alone (see [why the goal changed](../../../README.md#why-the-goal-changed)).
