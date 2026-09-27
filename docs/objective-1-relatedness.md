# Objective 1: genetic relatedness

What Objective 1 asks, and what each of its methods and outputs means, with a small worked example.

> **Research question:** How genetically similar or different are the chile pepper varieties based on SNP markers?
>
> **Methods:** genetic distance matrix, hierarchical clustering, PCA visualization
>
> **Output:** dendrogram, PCA plot

## A tiny example

Four made-up peppers and five DNA spots. The real data has 126 peppers and about 35,000 spots.

```
            spot1  spot2  spot3  spot4  spot5
Pepper A     GG     CC     TT     AA     GG
Pepper B     GG     CC     TT     AA     AG
Pepper C     AA     TT     CC     GG     AA
Pepper D     AA     TT     CC     AG     AA
```

## Research question

Which peppers have nearly the same DNA (close relatives), and which have very different DNA (distant)? "SNP markers" are the DNA spots being compared.

## Method 1: genetic distance matrix

**Compare every pair and count how different they are.** Count how many DNA letters differ across all spots, then divide by the total number of letters (2 per spot × 5 spots = 10). That gives a score from 0 (identical) to 1 (completely different):

```
        A     B     C     D
A      0    0.1   1.0   0.9
B     0.1    0    0.9   0.8
C     1.0   0.9    0    0.1
D     0.9   0.8   0.1    0
```

For example, A and B differ only at spot 5 (`GG` vs `AG`): 1 letter out of 10, so 0.1. They are very similar. A and C differ at every letter, so 1.0.

For the real data this table is **126 × 126**: a similarity score for every pair of peppers.

## Method 2: hierarchical clustering

**Build a family tree from the table**, joining the closest pairs first:

1. The closest pairs are A–B (0.1) and C–D (0.1), so each pair is joined.
2. Next, the two groups {A, B} and {C, D} are joined. They are far apart (about 0.9).

"Hierarchical" means groups are built inside groups: pairs join into small families, and small families join into bigger ones.

## Method 3: PCA visualization

**Squash all the DNA spots into a 2-D map.** Each pepper has thousands of numbers, which cannot be drawn directly. PCA finds the two directions in which the peppers differ most and uses them as the x and y axes. Peppers with similar DNA land close together.

```
   ▲
   │  A●●B
   │
   │
   │              C●●D
   └──────────────────►
```

## Output 1: dendrogram

The **family tree** from Method 2, drawn as a picture:

```
    ┌──────────┐          ← joined late: distant relatives
  ┌─┴─┐      ┌─┴─┐        ← joined early: close relatives
  A   B      C   D
```

The height where two branches meet shows how different they are: low means close relatives, high means distant.

## Output 2: PCA plot

The **map** from Method 3: one dot per pepper. Clumps of dots are genetic families.

## Why both outputs

They are two views of the same distances. The **tree** shows the exact order in which peppers group together. The **map** shows the overall picture at a glance. If both show the same families, the result is more trustworthy.

An exploratory check of the real data suggests three families: 45 named varieties (NuMex Big Jim, Sandia, …), 60 accessions named `NMCA…`, and 21 breeding lines named `20C…`. The final analysis should confirm this.
