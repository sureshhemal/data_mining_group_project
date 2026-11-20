# Anomaly scores and consensus

Every method's scores in one table, and the vote that turns them into one status per variety.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [Isolation Forest](isolation-forest.md) · **Next:** [checks](checks.md)

## 1. The scores table

`AnomalyDetection` runs each method, times it, and collects the scores:

```python
typer.echo('scoring the varieties for anomalies')
scores_by_method = {method: self._timed(method, detector, data) for method, detector, data in detectors}
scores = AnomalyScores().run(scores_by_method).save().get()
```

`_timed()` runs one method and prints how long it took:

```python
@staticmethod
def _timed(method: str, detector: AnomalyDetector, data: DataFrame) -> DataFrame:
    start = time.perf_counter()
    scores = detector.run(data).get()
    typer.echo(f'  {method:20s} {(time.perf_counter() - start) * 1000:8.1f} ms')

    return scores
```

The times are printed, not saved: they change from run to run, and every saved file must be the same on every run.

`AnomalyScores`, in `anomaly/anomaly_scores.py`, puts each method's `score` column side by side:

```python
def run(self, scores_by_method: dict[str, pd.DataFrame]) -> Self:
    self._result = pd.DataFrame({method: scores['score'] for method, scores in scores_by_method.items()})

    return self
```

The columns are matched by `GBS id`, so the methods need not list the varieties in the same order. Saved as `anomaly_scores.csv`, 126 rows × 5 columns.

## 2. Why the scores are not compared directly

Each method has its own scale: a relative distance around 1, a distance of about 0.1, an LOF around 1 and an Isolation Forest score around 0.5. A fixed threshold per method, such as "LOF above 1.5", would flag anywhere from 0 to 9 varieties, depending on the method and on where the line is drawn:

| Method | Threshold | Flags |
|---|---|---|
| centroid distance | above 2 × the median | 2 |
| k-NN distance | boxplot rule, above Q3 + 1.5 × IQR | 0 |
| LOF (10 neighbors) | boxplot rule | 9 |
| Isolation Forest | above 0.6 | 0 |

Votes counted that way would mostly say which threshold was chosen. So each method flags its **top n** instead, the same number for every method. Our question is a ranking, which accessions are most distinct, so the top n fits it.

## 3. What happens

1. **Flag:** each voting method flags its 6 highest-scoring varieties, about 5% of 126.
2. **Count:** a variety's votes are the number of methods that flag it.
3. **Status:**

| Votes | Status |
|---|---|
| 4, all of them | strong |
| 2 or 3 | moderate |
| 1 | weak |
| 0 | normal |

4. **Nearest relative:** each variety's most similar other variety, and their IBS. It shows whether an anomaly stands alone or is one of a distinct pair.

**Who votes.** `VOTERS`, in `anomaly/anomaly_method.py`: the centroid distance, the k-NN distance, LOF with 10 neighbors and Isolation Forest. One vote per method, so LOF votes once.

### The equations

$V$ is the set of voting methods, $|V| = 4$, and $\text{score}_m(x)$ the score of variety $x$ by method $m$. $\text{rank}_m(x)$ is its place when the 126 scores are sorted from highest, 1 being the highest.

**A flag**, 1 if $x$ is in method $m$'s top $n$, with $n = 6$:

```math
f_m(x) = \begin{cases}
1 & \text{if } \text{rank}_m(x) \le n \\
0 & \text{otherwise}
\end{cases}
```

**The votes:**

$$\text{votes}(x) = \sum_{m \in V} f_m(x)$$

**The status:**

```math
\text{status}(x) = \begin{cases}
\text{strong} & \text{if } \text{votes}(x) = |V| \\
\text{moderate} & \text{if } 2 \le \text{votes}(x) < |V| \\
\text{weak} & \text{if } \text{votes}(x) = 1 \\
\text{normal} & \text{if } \text{votes}(x) = 0
\end{cases}
```

**The nearest relative**, the most similar other variety:

$$r(x) = \arg\max_{y \ne x} \text{IBS}(x, y)$$

For Machete: $f = 0$ for the centroid distance (20th), and $f = 1$ for the k-NN distance (3rd), LOF (1st) and Isolation Forest (4th), so $\text{votes} = 0 + 1 + 1 + 1 = 3$, moderate.

### A tiny example

Five varieties, three methods, each flagging its top 2:

| | first | second | third | Votes | Status |
|---|---|---|---|---|---|
| A | ✓ | ✓ | ✓ | 3 | strong |
| B | ✓ | | | 1 | weak |
| C | | ✓ | | 1 | weak |
| D | | | | 0 | normal |
| E | | | ✓ | 1 | weak |

### The class

`AnomalyConsensus`, in `anomaly/anomaly_consensus.py`:

```python
ANOMALOUS = ('strong', 'moderate')

# about 5% of the 126 varieties
TOP = 6


class AnomalyConsensus(Calculation, Savable):
    def __init__(self, voters: Sequence[str] = VOTERS, top: int = TOP):
        self.voters = list(voters)
        self.top = top
```

- **`voters` and `top`** have the defaults above. [The checks](checks.md) build it with others.
- **`ANOMALOUS`**: the statuses that count as anomalies, for the silhouette check.

### `run()`, line by line

```python
def run(self, scores: pd.DataFrame, ibs_matrix: pd.DataFrame) -> Self:
    flags = pd.DataFrame({method: self._flagged(scores[method]) for method in self.voters})
    votes = flags.sum(axis=1)

    others = ibs_matrix.where(~np.eye(len(ibs_matrix), dtype=bool))

    self._result = flags.assign(
        votes=votes,
        status=votes.map(self._status),
        **{'nearest relative': others.idxmax(axis=1), 'IBS with nearest relative': others.max(axis=1)},
    )

    return self


def _flagged(self, scores: pd.Series) -> pd.Series:
    return pd.Series(scores.index.isin(scores.nlargest(self.top).index), index=scores.index)
```

**1. `_flagged()`**: `scores.nlargest(6)` is the method's top 6; each variety gets True if it is among them.

**2. `flags.sum(axis=1)`**: True counts as 1, so the sum across the voting columns is the votes.

**3. `votes.map(self._status)`**: the status table above.

**4. `ibs_matrix.where(~np.eye(…))`**: the IBS matrix with its diagonal blanked, since every variety is identical to itself. `idxmax` then gives each variety's closest other variety, and `max` their IBS.

## 4. Our numbers

| Status | Varieties |
|---|---|
| strong | 1 |
| moderate | 2 |
| weak | 14 |
| normal | 109 |

| Variety | Centroid | k-NN | LOF | iForest | Status | Nearest relative (IBS) |
|---|---|---|---|---|---|---|
| 15C427 (GBS298) | ✓ | ✓ | ✓ | ✓ | **strong** | 15C425 (0.933) |
| 15C425 (GBS296) | ✓ | ✓ | | ✓ | **moderate** | 15C427 (0.933) |
| Machete (GBS863) | | ✓ | ✓ | ✓ | **moderate** | NMCA11330 (0.784) |
| Mammoth (GBS637) | | | | ✓ | weak | Devil (0.867) |
| NMCA10406 (GBS646) | ✓ | | | | weak | Godfathers Pizza (0.858) |

- **15C427 and 15C425 are a distinct pair.** Each is the other's nearest relative, at 0.933, close to the typical variety's 0.923. But neither shares more than 0.78 with anyone else. 15C425 misses LOF's top 6 by two places (8th).
- **Machete is alone.** Its nearest relative shares only 0.784.
- **The 14 weak ones are each flagged by one method only**, so no two ways of looking at the data agree on them.

Against the outliers the group saw in the PCA plot (midterm report, Fig. 1a):

| In the PCA plot | Variety | Status |
|---|---|---|
| cluster 2, at (90, 10) | 15C427 and 15C425 | strong and moderate |
| cluster 1, at (−59, −15) | Machete | moderate |
| cluster 1, at (−64, 0) | Durkee Cayenne | normal; LOF ranks it 7th |
| cluster 3, at (43, −152) | 20C244 | normal |
| cluster 3, at (43, −145) | Mesilla | normal; 3rd by LOF with 5 neighbors only |

## 5. What comes out

`anomaly_consensus.csv`, 126 rows × 8 columns:

```
GBS id,centroid distance,k-NN distance,LOF (10 neighbors),isolation forest,votes,status,nearest relative,IBS with nearest relative
GBS298,True,True,True,True,4,strong,GBS296,0.9326…
```

`AnomalyDetection().run()` returns this table.

## 6. What comes with it

- **`Output.ANOMALY_SCORES`** = `anomaly_scores.csv`, **`Output.ANOMALY_CONSENSUS`** = `anomaly_consensus.csv`.
- **Tests** (`tests/anomaly/test_anomaly_scores.py`): one row per variety and one column per method; scores matched by `GBS id`; saved with `GBS id` first.
- **Tests** (`tests/anomaly/test_anomaly_consensus.py`):
  - each method flags its top n
  - only the voters vote
  - the status comes from the votes: strong, moderate, weak, normal
  - each variety's nearest relative and their IBS
  - the inputs are not changed
  - saved with `GBS id` first
- **Tests** (`tests/anomaly/test_anomaly_method.py`): the methods' names, and that each votes once, LOF with 10 neighbors.
