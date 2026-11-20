# chile-pepper

Genetic relatedness and anomaly detection in chile peppers using DNA markers. This is a group project for Introduction to Data Mining.

**The data:** 126 chile pepper varieties from the NMSU Chile Pepper Breeding and Genetics Program. For each variety there are:

- its genotype at about 44,700 DNA markers (SNPs), which is all the analysis uses
- carotenoid content: capsanthin, α-carotene and β-carotene, which it does not use (see [why](#why-the-goal-changed))

**The objectives:**

1. How genetically similar are the varieties? (IBS similarity, PCA, k-means, UPGMA, spectral clustering)
2. Which varieties are genetically distinct? Can anomaly detection find them from the SNPs, and are they the outliers the PCA plot seems to show? (distance to the cluster centroid, k-NN distance, LOF, Isolation Forest)

### Why the goal changed

The proposal and the midterm report aimed to predict total carotene from the SNPs and find the SNPs that matter most. The NMSU Pepper Breeding Program advised that the carotenoids should not be added into one total: each has to be treated on its own. That needs a different framework from the one we proposed, so prediction and feature importance were dropped.

The PCA plot in the midterm report (Fig. 1a) shows a few varieties set apart from their clusters. Objective 2 checks those with anomaly detection, on the SNPs alone, and looks for distinct varieties the plot does not show.

### Plan

| Step | Status |
|---|---|
| Preprocessing, IBS similarity, PCA | done |
| Clustering (k-means, UPGMA, spectral) for K = 2 … 10, scored by silhouette: K = 3 is best | done |
| Anomaly scores: four methods, one score per variety each | done |
| Consensus: each method flags its top *n*, and the votes give each variety a status | done: 15C427 strong, 15C425 and Machete moderate |
| Checks: the same varieties flagged across seeds, neighbors and *n*; the silhouette with and without them | done |
| `04_anomalies` notebook: the charts and tables for the report | done |
| Final report and slides, due Sun 29 Nov, 11:59 pm; presentations on 30 Nov and 2 Dec | to do |

How each step works is in [docs/analyzer/readme.md](docs/analyzer/readme.md#7-anomaly-detection).

**How the analysis works:** start at [docs/analyzer/readme.md](docs/analyzer/readme.md). It maps every step `analyze` runs, in order, and links to a page for each one.

## Setup

### 1. Install uv (once per computer)

- **macOS:** `brew install uv`
- **Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

### 2. Install the project

From the `chile_pepper` folder:

```
uv sync
```

Run it again after every pull.

Then, once per clone:

```
uv run nbstripout --install
```

This makes git leave out the notebooks' outputs whenever you commit them (see [Notebooks](#3-notebooks)).

### 3. Add the data

```
mkdir -p storage/data/raw
```

Put `Supplementary_file_Revised.xlsx` in `storage/data/raw/`.

### 4. Create your `.env`

```
cp .env.example .env
```

Change these in `.env` if your files are somewhere else:

| Setting | Default |
|---|---|
| `RAW_DATA_FILE` | `storage/data/raw/Supplementary_file_Revised.xlsx` |
| `PROCESSED_DATA_DIR` | `storage/data/processed` |
| `FIGURES_DIR` | `storage/output/figures` |

Paths can be:

- relative to the project folder: `storage/data/raw/Supplementary_file_Revised.xlsx`
- from your home folder: `~/Downloads/Supplementary_file_Revised.xlsx`
- absolute: `/Users/you/Downloads/Supplementary_file_Revised.xlsx`

The sheets, their columns and how they connect are described in [docs/data-format.md](docs/data-format.md).

## Running the project

`uv run` always uses the project's `.venv`, so there is no need to activate it.

### 1. Convert the workbook to CSV

```
uv run chile-pepper convert           # asks before replacing files that are there
uv run chile-pepper convert --force   # replaces them without asking
```

Reads the workbook at `RAW_DATA_FILE` and writes `phenotypes.csv` and `genotypes.csv` to `PROCESSED_DATA_DIR`, exact copies of sheets S1 and S2. Run it again whenever the workbook changes.

### 2. Analyze

```
uv run chile-pepper analyze
```

Runs the analysis on the converted CSV files. For now it loads them, preprocesses the genotypes and writes them to `preprocessed_genotypes.csv`, calculates how genetically similar each pair of varieties is and writes the 126 × 126 matrix to `ibs_similarity.csv`, runs a PCA of the genotypes and writes `pca_coordinates.csv` and `pca_explained_variance.csv`, then clusters the varieties by k-means, UPGMA and spectral clustering for K = 2 … 10 and writes `k_means_clusters_k2.csv` … `_k10.csv`, `upgma_clusters_k2.csv` … `_k10.csv` and `spectral_clusters_k2.csv` … `_k10.csv`, then scores every method for every K by silhouette and writes `silhouette_scores.csv`, then scores every variety for anomalies by four methods and writes `anomaly_scores.csv`, counts their votes into `anomaly_consensus.csv`, and checks the result in `anomaly_stability.csv` and `anomaly_silhouette.csv`. Every file goes to `PROCESSED_DATA_DIR` and is replaced on every run. How each step works is in [docs/analyzer/readme.md](docs/analyzer/readme.md). Each stage of the project is added to this same command as it is built.

### 3. Notebooks

The notebooks in `notebooks/` draw the charts. They calculate nothing: they read the CSV files that `analyze` writes, so run `uv run chile-pepper analyze` first.

| Notebook | Charts |
|---|---|
| `03_relatedness` | Objective 1: silhouette score by K, cluster sizes by K, the IBS similarity grouped by cluster, the PCA's explained variance, the PCA map by cluster, and where each method splits one more cluster |
| `04_anomalies` | Objective 2: each method's scores sorted, who each method flags, the PCA map with the anomalies and the Fig. 1a outliers marked, LOF with 5 and 10 neighbors, how much the methods agree, the stability of the votes; and the tables for the report (top 6 per method, the consensus, the Fig. 1a check, the silhouette with and without the anomalies) |

**In the browser:**

```
uv run jupyter lab
```

**In PyCharm:** go to *Settings → Project → Python Interpreter* and select `.venv/bin/python` in this folder, which `uv sync` created. Then open a notebook and run its cells.

Charts are saved to `FIGURES_DIR` as PNG files, which are not committed. Notebooks are committed **without their outputs**: run a notebook to see its charts.

Once you have run `uv run nbstripout --install`, git does this for you: on every commit it leaves out the outputs, while your own copy keeps them. `.gitattributes` tells git which files this applies to. Every pull request also runs `nbstripout --verify`, and fails if a notebook was committed with outputs. To fix that, run `uv run nbstripout notebooks/*.ipynb` and commit again.

### Tests

```
uv run pytest        # run the tests in tests/
uv run pytest -v     # one line per test
```

Tests never use your `.env` or `storage/`. `tests/conftest.py` points every setting at `tests/fixtures/` or a temporary folder, and a new setting must be added there too.

The tests also run on every pull request, through `.github/workflows/tests.yml`.

### Linting and formatting

```
uv run ruff check --fix   # find problems such as unused imports or double quotes, and fix the ones ruff can
uv run ruff format        # lay out the code the same way everywhere: quotes, spacing, line breaks
```

Run both before pushing. Every pull request runs `ruff check` and `ruff format --check` too, and fails if `ruff` finds a problem or a file is not formatted. The settings are under `[tool.ruff]` in `pyproject.toml`; lines can be up to 120 characters, and strings use single quotes (docstrings keep `"""`).

### Adding a package

```
uv add scikit-learn      # a package the analysis needs
uv add --dev ruff        # a tool only for development
```

Both commands update `pyproject.toml` and `uv.lock`. Commit those two files so everyone gets the same versions with `uv sync`.

## Project structure

```
chile_pepper/
├── storage/                ← kept in git, but everything inside it is local only
│   ├── data/
│   │   ├── raw/            ← the dataset, as received (RAW_DATA_FILE)
│   │   └── processed/      ← files generated by the code, starting with the CSV copies (PROCESSED_DATA_DIR)
│   └── output/
│       └── figures/        ← charts for the report and slides
├── docs/                   ← analyzer/readme.md (start here: how analyze works, one page per step), project-goal.md (the goal in simple terms), data-format.md, reports/mid-term-report/ (the LaTeX midterm report)
├── notebooks/              ← one notebook per stage, numbered
├── src/chile_pepper/       ← the shared code the notebooks use
└── tests/
```

## Notes for the code

### Configuration

The config module is the only code that reads `.env`. Everything else asks the config module for settings.

- **Expand `~`.** Neither python-dotenv nor Python's file functions turn `~` into the home folder on their own.
- **Resolve relative paths from the project folder, not from the current working directory.** Jupyter runs each notebook from inside `notebooks/`, so a plain relative path would be looked up in `notebooks/storage/...` and not found.
- **Use a default when a setting is missing,** so the project works without a `.env` if the data is in the default place.
- **Take every path from `.env`,** never hard-coded outside the config module, so each person can keep their files wherever they like.
- **Create a folder before writing to it,** such as `PROCESSED_DATA_DIR`. A fresh clone contains only the empty `storage/` folder.

### Settings and analysis parameters

- **`.env`** is only for things that differ between computers, such as where the data lives.
- **Analysis parameters** belong in the code and are committed. These include missing-data cut-offs, the minor allele frequency threshold, the random seed and the number of cross-validation folds. They have to be the same for everyone, and they are part of the method the report describes.
