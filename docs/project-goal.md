# The project goal in simple terms

What the project is trying to do, explained with a story about people and photos instead of DNA. No genetics or statistics knowledge needed. For the details of each part, see the other files in `docs/`.

## The story: 126 strangers at a reunion

Imagine a big reunion with **126 people**. Nobody wears a name tag, and nobody knows who is related to whom. You do have:

- **a close-up photo of each person**, showing thousands of small features (eye colour, nose shape, ear shape, hair type…)
- **one blood test result for each person**, like a vitamin level. This test is expensive and slow.

In our project:

| Reunion | Chile project |
|---|---|
| 126 people | 126 chile varieties |
| a photo of each person | the DNA of each chile |
| thousands of small features | about 44,700 SNPs |
| one feature, e.g. eye colour: brown / blue / mixed | one SNP: `GG` / `AA` / `AG` |
| the expensive blood test | carotene, which needs a lab |

## Goal 1: Find the families

**Look only at the photos and work out who is related.**

- Compare two people feature by feature. If they share almost everything, they are probably siblings. If they share little, they are probably strangers.
- Do this for every pair to get a big "how different are these two?" table → the **distance matrix**.
- Join the most similar people first, then small families into bigger ones → the **family tree (dendrogram)**.
- Put everyone on a map where look-alikes stand close together → the **PCA plot**.

A quick look at our data suggests **3 big families**: the named NuMex varieties, the `NMCA` accessions, and the `20C` breeding lines.

More: [IBS similarity](analyzer/relatedness/ibs-similarity.md), [PCA](analyzer/relatedness/pca.md), [k-means](analyzer/clustering/k-means.md), [UPGMA](analyzer/clustering/upgma.md), [spectral](analyzer/clustering/spectral.md), [silhouette](analyzer/evaluation/silhouette.md).

## Goal 2: Guess the blood test from the photo

**Can you predict someone's vitamin level just by looking at their photo?**

- Learn from people whose photo **and** blood test you have.
- Then guess for people whose blood test you hide, and check how close the guesses are.
- If the guesses are good, you can skip the expensive test next time.

For chiles: a breeder could test a **tiny seedling's DNA** and know its carotene, without growing the plant for months and paying for lab work.

## Goal 3: Which features give it away?

**Which few features did the guessing rely on most?**

Maybe "people with this ear shape usually have high vitamin". Then you only need to check that one feature, not the whole photo.

For chiles: we look for **a few important SNPs** that point to high carotene. They are cheap to test and good clues for biologists.

## One warning

Sometimes a feature isn't the real reason, it just **shows which family someone belongs to**. If one family happens to have high vitamin, any feature typical of that family will "predict" it, even if it has nothing to do with vitamin.

So in Goal 3 we must ask: **is this SNP really linked to carotene, or does it just mark the family?** That's why Goal 1 matters for Goals 2 and 3.

## The cleaning before all this

| What we do | Reunion version |
|---|---|
| drop unused columns | ignore the camera details printed on the photo |
| drop SNPs with `NN` | ignore features that are blurry in someone's photo |
| drop invalid values | ignore features that are impossible to read |
| drop rare SNPs (planned) | ignore features everyone has (two eyes) or only one person has (a scar) |
| encode as numbers | write each feature as a score the computer can compare |

More: [drop unused columns](analyzer/preprocessor/drop-unused-columns.md), [drop unusable SNPs](analyzer/preprocessor/drop-unusable-snps.md), [encode genotypes](analyzer/preprocessor/encode-genotypes.md).

## In one line

**Using only DNA "photos", we find the chile families (1), check whether the photo can replace the expensive carotene test (2), and find the few DNA spots that matter most (3).**
