# Anomaly checks

Whether the consensus holds up: the same anomalies when the settings change, and cleaner clusters without them.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [consensus](consensus.md)

No one has labelled which varieties really are anomalies, so precision, recall and ROC curves cannot be used. Two checks that need no labels take their place.

## 1. What goes in

The scores and the consensus from [the previous step](consensus.md), the IBS matrix, the genotypes (to rerun Isolation Forest) and the K = 3 clusters.

### The step

The checks run at the end of `AnomalyDetection`:

```python
typer.echo('checking the anomalies')
AnomalyStability().run(scores, ibs_matrix, genotypes).save()
AnomalySilhouette().run(ibs_matrix, labels, consensus).save()

return consensus
```

They run here, not in `Evaluation`, because they need the consensus, and `Evaluation` runs before step 7.

## 2. Stability

**Question:** do the same varieties come out on top when a setting changes? If a small change moved them, the result would be luck.

`AnomalyStability`, in `anomaly/anomaly_stability.py`, counts each variety's votes again under each change:

| Column | What changes |
|---|---|
| `as run` | nothing: the consensus's own votes |
| `top 10` | each method flags its top 10, not 6 |
| `LOF (5 neighbors)` | LOF votes with 5 neighbors, not 10 |
| `forest seed 1` … `4` | Isolation Forest with another seed |

In equations: a setting $\theta$ is a choice of the top $n$, the voting methods $V$, and the Isolation Forest seed. As run, $\theta_0$ is $n = 6$, LOF with 10 neighbors, and seed 0. Each column is

$$\text{votes}_\theta(x) = \sum_{m \in V_\theta} f_{m,\theta}(x)$$

with $f_{m,\theta}(x) = 1$ when $x$ is in method $m$'s top $n_\theta$ under that setting, as on the [consensus page](consensus.md#the-equations). An anomaly is stable when $\text{votes}_\theta(x) \ge 2$ under every $\theta$.

```python
def run(self, scores: pd.DataFrame, ibs_matrix: pd.DataFrame, genotypes: pd.DataFrame) -> Self:
    with_lof_5 = [
        AnomalyMethod.LOF_5_NEIGHBORS if method == AnomalyMethod.LOF_10_NEIGHBORS else method for method in VOTERS
    ]

    votes = {
        'as run': self._votes(AnomalyConsensus(), scores, ibs_matrix),
        f'top {self.wider_top}': self._votes(AnomalyConsensus(top=self.wider_top), scores, ibs_matrix),
        AnomalyMethod.LOF_5_NEIGHBORS: self._votes(AnomalyConsensus(with_lof_5), scores, ibs_matrix),
    }
    for seed in self.other_seeds:
        forest = IsolationForest(seed).run(genotypes).get()['score']
        reseeded = scores.assign(**{AnomalyMethod.ISOLATION_FOREST: forest})
        votes[f'forest seed {seed}'] = self._votes(AnomalyConsensus(), reseeded, ibs_matrix)

    self._result = pd.DataFrame(votes)

    return self
```

- **`with_lof_5`**: the voters, with LOF at 5 neighbors in place of 10.
- **`scores.assign(…)`**: a copy of the scores with the Isolation Forest column replaced; `scores` is not changed.
- **`_votes()`** runs `AnomalyConsensus` and keeps its `votes` column.

### Our numbers

| Variety | as run | top 10 | LOF, 5 | seeds 1–4 |
|---|---|---|---|---|
| 15C427 | 4 | 4 | 3 | 4, 4, 4, 4 |
| 15C425 | 3 | 4 | 3 | 3, 3, 3, 3 |
| Machete | 3 | 3 | 2 | 3, 3, 3, 3 |
| Mammoth | 1 | 1 | 2 | 1, 1, 1, 1 |
| NMCA10406 | 1 | 3 | 1 | 1, 1, 1, 1 |
| Godfathers Pizza – 10855 | 0 | 3 | 0 | 0, 0, 0, 0 |

- **The three anomalies hold** under every change: never fewer than 2 votes.
- **The seed does not matter** for them: the same votes under all five seeds.
- **The top 10 adds two moderate ones in cluster 1**, NMCA10406 and Godfathers Pizza, which are each other's nearest relatives (IBS 0.858). They are a possible second distinct pair, weaker than the 15Cs.
- **LOF with 5 neighbors moves votes around in cluster 3** (Mammoth, Nematador up to 2), as seen on the [LOF page](local-outlier-factor.md#3-our-numbers).

Saved as `anomaly_stability.csv`, 126 rows × 7 columns.

## 3. Silhouette with and without the anomalies

**Question:** do the clusters fit better once the anomalies are set aside? An anomaly does not belong well anywhere, so taking it out should raise the [silhouette](../evaluation/silhouette.md).

`AnomalySilhouette`, in `anomaly/anomaly_silhouette.py`, scores the K = 3 clusters twice: with all varieties, and without the strong and moderate ones. The weak ones stay: one method alone is not enough to set a variety aside.

### The equations

For a set of varieties $X$, each in its K = 3 cluster $C(x)$, with $d(x, y) = 1 - \text{IBS}(x, y)$, as on the [silhouette page](../evaluation/silhouette.md#2-what-happens):

$$a(x) = \frac{1}{|C(x) \cap X| - 1} \sum_{y \in C(x) \cap X,\ y \ne x} d(x, y)$$

$$b(x) = \min_{C \ne C(x)} \frac{1}{|C \cap X|} \sum_{y \in C \cap X} d(x, y)$$

$$s(x) = \frac{b(x) - a(x)}{\max\big(a(x), b(x)\big)}, \qquad S(X) = \frac{1}{|X|} \sum_{x \in X} s(x)$$

The two rows are $S$ over all 126 varieties, and $S$ over the ones kept:

$$X' = \lbrace x : \text{status}(x) \notin \lbrace \text{strong}, \text{moderate} \rbrace \rbrace$$

$X'$ changes $a$ and $b$ too: the anomalies are no longer in anyone's averages. The clusters themselves are not redone. $S$ needs from 2 to $|X| - 1$ clusters; otherwise there is none.

```python
def run(self, ibs_matrix: pd.DataFrame, clusters: pd.Series, consensus: pd.DataFrame) -> Self:
    distances = 1 - ibs_matrix
    kept = distances.index[~consensus.loc[distances.index, 'status'].isin(ANOMALOUS)]

    rows = {
        'all varieties': self._row(distances, clusters),
        'without the anomalies': self._row(distances.loc[kept, kept], clusters),
    }
    self._result = pd.DataFrame.from_dict(rows, orient='index').rename_axis('varieties scored')

    return self


@staticmethod
def _row(distances: pd.DataFrame, clusters: pd.Series) -> dict[str, float]:
    labels = clusters.loc[distances.index]

    # the silhouette needs from 2 to n - 1 clusters
    if not 2 <= labels.nunique() <= len(labels) - 1:
        return {'count': len(labels), 'silhouette': np.nan}

    return {'count': len(labels), 'silhouette': silhouette_score(distances, labels, metric='precomputed')}
```

- **`kept`**: the varieties whose status is not strong or moderate.
- **`distances.loc[kept, kept]`**: the distance matrix without their rows and columns. The clusters are not redone: the same K = 3 clusters, minus the anomalies.
- **The `if`**: with too few varieties or clusters left, there is no silhouette. It only happens on small test data.

It uses scikit-learn's `silhouette_score` directly, not `SilhouetteScores`, so that `anomaly/` does not import `relatedness/`.

### Our numbers

| Varieties scored | Count | Silhouette |
|---|---|---|
| all varieties | 126 | 0.4422 |
| without the anomalies | 123 | **0.4479** |

Setting aside the 15C pair and Machete raises the silhouette by 0.006. A small rise, as expected from 3 varieties out of 126, but in the expected direction. On the [silhouette page](../evaluation/silhouette.md#inside-the-k--3-score), 15C427 is already cluster 2's weakest fit.

Saved as `anomaly_silhouette.csv`, 2 rows × 2 columns.

## 4. What comes out

```
checking the anomalies
  anomaly_stability.csv    126 rows × 7 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_stability.csv
  anomaly_silhouette.csv      2 rows × 2 columns
  saved to <PROCESSED_DATA_DIR>/anomaly_silhouette.csv
```

Nothing is returned: `AnomalyDetection` returns the consensus.

## 5. What comes with it

- **`Output.ANOMALY_STABILITY`** = `anomaly_stability.csv`, **`Output.ANOMALY_SILHOUETTE`** = `anomaly_silhouette.csv`.
- **Tests** (`tests/anomaly/test_anomaly_stability.py`):
  - one column per change of setting
  - `as run` is the consensus's votes
  - a wider top never takes a vote away
  - LOF with 5 neighbors votes in place of LOF with 10
  - the inputs are not changed
  - saved with `GBS id` first
- **Tests** (`tests/anomaly/test_anomaly_silhouette.py`):
  - without a stray variety, the clusters fit better
  - strong and moderate are left out, weak is kept
  - too few clusters left give no silhouette
  - the inputs are not changed
  - saved with one row for each set of varieties
- **Tests** (`tests/cli/pipeline/test_anomaly_detection.py`): `AnomalyDetection` saves the scores, the consensus and both checks, and says what it is doing.
