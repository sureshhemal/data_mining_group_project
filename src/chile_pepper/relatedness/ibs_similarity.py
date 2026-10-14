"""Calculate pairwise IBS similarity between chile pepper varieties."""

import numpy as np
import pandas as pd


class IbsSimilarity:
    """Calculate genetic similarity using encoded SNP genotypes."""

    def run(self, genotypes: pd.DataFrame) -> pd.DataFrame:
        # Select the 126 variety columns
        varieties = [
            col for col in genotypes.columns
            if col.startswith("GBS")
        ]

        # Get the preprocessed genotype values
        encoded = genotypes[varieties].to_numpy(dtype=np.int8)

        if encoded.shape[0] == 0 or not np.isin(encoded, [0, 1, 2]).all():
            raise ValueError("Expected nonempty SNP data encoded as 0, 1, or 2")

        # Convert the existing encoding to allele-copy counts:
        # Existing: 0 = mixed, 1 = rare, 2 = common
        # IBS:      1 = mixed, 0 = rare, 2 = common
        dosage = np.array([1, 0, 2], dtype=np.int8)[encoded]

        n = len(varieties)
        m = len(dosage)

        # Each variety is identical to itself
        similarity = np.eye(n, dtype=float)

        # Compare each pair of varieties
        for i in range(n):
            for j in range(i + 1, n):
                differences = np.abs(
                    dosage[:, i] - dosage[:, j]
                ).sum()

                score = 1 - differences / (2 * m)

                similarity[i, j] = score
                similarity[j, i] = score

        return pd.DataFrame(
            similarity,
            index=varieties,
            columns=varieties,
        )
