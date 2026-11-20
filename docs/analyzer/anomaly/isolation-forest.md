# Isolation Forest

The fourth anomaly score: how quickly random cuts on single SNPs separate each variety from the rest.

> **In the flow:** [analyzer](../readme.md) · **Previous:** [LOF](local-outlier-factor.md) · **Next:** [consensus](consensus.md)

The other three methods all measure distances. Isolation Forest does not: it counts how many random cuts it takes to get a variety on its own. Anomalies are "few and different", so they are cut off quickly.

## 1. What goes in

**The preprocessed genotypes**, from [encode genotypes](../preprocessor/encode-genotypes.md): every variety at all 42,752 SNPs, as 2, 1 or 0.

All the SNPs, not the PCA coordinates or 1 − IBS: each cut looks at one SNP, so the number of SNPs does not blur anything. A variety unusual at a small set of SNPs can still be cut off quickly, while a distance over all of them would average that away.

### The class

`IsolationForest`, in `anomaly/isolation_forest.py`:

```python
class IsolationForest(AnomalyDetector):
    trees = 100

    def __init__(self, seed: int = 0):
        self.seed = seed
```

- **`trees = 100`**: the number of trees. The average path length settles well before 100.
- **`seed`**: the cuts are random, so a fixed seed makes every run give the same scores. [The checks](checks.md) rerun it with seeds 1 to 4.

## 2. What happens

**One tree (an iTree):**

1. Pick a random SNP.
2. Pick a random cut between its lowest and highest value, e.g. "below 1.3".
3. Split the varieties into the two sides.
4. Repeat on each side, until every variety is alone.
5. A variety's **path length** is the number of cuts it took.

**The forest:** 100 trees, each with its own random cuts. Each tree is grown on a subsample of up to 256 varieties; we have 126, so every tree uses all of them.

### The equations

**The path length** $h_t(x)$: the number of cuts from the root of tree $t$ to the leaf where $x$ ends up alone. Averaged over the $T = 100$ trees:

$$E[h(x)] = \frac{1}{T} \sum_{t=1}^{T} h_t(x)$$

**The yardstick** $c(n)$: the average path length of a variety in a tree grown on $n$ varieties, the average depth of an unsuccessful search in a binary search tree:

$$c(n) = 2H(n - 1) - \frac{2(n - 1)}{n}, \qquad H(i) \approx \ln(i) + 0.5772$$

$H(i)$ is the harmonic number, and 0.5772 is Euler's constant. For our $n = 126$:

$$c(126) = 2\left(\ln 125 + 0.5772\right) - \frac{2 \cdot 125}{126} = 10.811 - 1.984 = 8.827$$

**The score**:

$$s(x) = 2^{-E[h(x)] / c(n)}$$

| $E[h(x)]$ | $s(x)$ | Means |
|---|---|---|
| $\to 0$ | $\to 1$ | cut off almost at once: an anomaly |
| $= c(n)$ | $= 0.5$ | as many cuts as expected: nothing special |
| $\to n - 1$ | $\to 0$ | the last to be cut off: deep inside the crowd |

Turned around, $E[h(x)] = -c(n) \log_2 s(x)$. So 15C427's score of 0.581 means it is cut off after $-8.827 \times \log_2 0.581 = 6.9$ cuts on average, and the median variety's 0.461 means $9.9$ cuts.

| Score | Means |
|---|---|
| near 1 | cut off in very few steps: an anomaly |
| about 0.5 or below | as many cuts as a typical variety: normal |

### A tiny example

Eight varieties at 10 SNPs: seven mostly 2, with a few 1s; the eighth all 0. Any SNP the tree picks has the eighth at one end, so a cut is likely to land between it and the rest: often one or two cuts isolate it. The seven alike varieties need several cuts each. The eighth scores highest, above 0.6.

### `run()`, line by line

```python
def run(self, genotypes: pd.DataFrame) -> Self:
    points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')

    forest = SklearnIsolationForest(n_estimators=self.trees, random_state=self.seed).fit(points)

    self._result = self._scored(-forest.score_samples(points), points.index)

    return self
```

**1. `genotypes.drop(columns=list(SNP_COLUMNS)).T`**: drops `rs#`, `alleles`, `chrom` and `pos`, and turns the table so each variety is a row and each SNP a column, as [k-means](../clustering/k-means.md) does.

**2. `SklearnIsolationForest(n_estimators=self.trees, random_state=self.seed)`**: scikit-learn's Isolation Forest. Its default subsample, `max_samples='auto'`, is the smaller of 256 and the number of varieties.

**3. `-forest.score_samples(points)`**: scikit-learn returns the score with its sign turned. Turning it back gives s(x), from 0 to 1.

## 3. Our numbers

The median score is 0.46.

| Variety | Cluster | Score |
|---|---|---|
| 15C427 (GBS298) | 2 | **0.581** |
| 15C425 (GBS296) | 2 | **0.574** |
| Mammoth (GBS637) | 3 | **0.567** |
| Machete (GBS863) | 1 | **0.556** |
| Devil (GBS640) | 3 | 0.541 |
| Nematador (GBS022) | 3 | 0.538 |

- **The top four are close together, then a small drop** from 0.556 to 0.541.
- **Mammoth is third here but not in the top six of any other method.** It sits inside cluster 3 in the PCA plot and has close relatives (Devil, at IBS 0.87), so distances do not flag it. Some subset of SNPs sets it apart.
- It took 0.2 seconds; the other three methods take a few milliseconds each.

## 4. What comes out

One row per variety, one `score` column: s(x).

## 5. What comes with it

- **No new dependency:** `IsolationForest` is part of scikit-learn.
- **Tests** (`tests/anomaly/test_isolation_forest.py`), on eight varieties, one all 0:
  - the variety unlike the rest scores highest
  - scores are between 0 and 1
  - the same seed gives the same scores; another seed gives others
  - one row per variety and one `score` column
  - the input is not changed
