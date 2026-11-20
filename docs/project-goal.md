# The project goal in simple terms

What the project is trying to do, explained with a story about people and photos instead of DNA. No genetics or statistics knowledge needed. For the details of each part, see the other files in `docs/`.

## The story: 126 strangers at a reunion

Imagine a big reunion with **126 people**. Nobody wears a name tag, and nobody knows who is related to whom. All you have is **a close-up photo of each person**, showing thousands of small features (eye colour, nose shape, ear shape, hair type…).

In our project:

| Reunion | Chile project |
|---|---|
| 126 people | 126 chile varieties |
| a photo of each person | the DNA of each chile |
| thousands of small features | about 44,700 SNPs |
| one feature, e.g. eye colour: brown / blue / mixed | one SNP: `GG` / `AA` / `AG` |

## Goal 1: Find the families

**Look only at the photos and work out who is related.**

- Compare two people feature by feature. If they share almost everything, they are probably siblings. If they share little, they are probably strangers.
- Do this for every pair to get a big "how alike are these two?" table → the **IBS similarity matrix**.
- Join the most similar people first, then small families into bigger ones → the **family tree (UPGMA)**.
- Put everyone on a map where look-alikes stand close together → the **PCA plot**.

Our data has **3 big families**: the named NuMex varieties, the `NMCA` accessions, and the `20C` breeding lines. All three clustering methods find the same three.

More: [IBS similarity](analyzer/relatedness/ibs-similarity.md), [PCA](analyzer/relatedness/pca.md), [k-means](analyzer/clustering/k-means.md), [UPGMA](analyzer/clustering/upgma.md), [spectral](analyzer/clustering/spectral.md), [silhouette](analyzer/evaluation/silhouette.md).

## Goal 2: Find the odd ones out

**Who doesn't really fit in any family?**

On the map, a few people stand apart from their family. But a map squeezes thousands of features into two directions, so it can make someone look apart who isn't, and hide someone who is. So we ask four questions, each a different way of being "odd":

| Question | Method |
|---|---|
| Is this person far from the middle of their own family? | distance to the cluster centroid |
| Are even their closest relatives far away? | k-NN distance |
| Is their spot emptier than their relatives' spots? | LOF (local outlier factor) |
| Can you pick them out of the crowd with just a few random features? | Isolation Forest |

Each question names its 6 oddest people out of all 126, not 6 from each family, so a family can have none or several. And odd means unlike everyone, not "seated at the wrong family's table": an odd one can still be closest to their own family.

Then the questions **vote**: someone named by all four is a strong odd one out, by two or three a moderate one, by one a weak one.

For chiles: these are the **genetically distinct varieties**. A breeder may want to know about them: a variety unlike the rest can bring new traits into a breeding program, or it can be a sample that was mixed up.

## One warning

**No one has told us who the odd ones out really are.** There is no answer sheet, so we can't measure how right we are. Instead we check that the answer is not luck:

- the same people are named when we change the settings (how many relatives to compare with, the random choices, how many to name)
- the families look cleaner once the odd ones are set aside

And "odd" is not the same as "wrong". Someone can stand out because they are from another family altogether, because people naturally vary, or because their photo was mislabelled. Only the breeders, who know where each variety came from, can say which.

## Why not the carotene?

The workbook also has three carotene measurements for each chile, like a blood test for each guest. The plan was to guess the total from the photo. The breeders told us the three should never be added into one total, each has to be studied on its own, and that is a different project. So we use only the photos.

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

**Using only DNA "photos", we find the chile families (1), then the varieties that don't really belong to any of them (2).**
