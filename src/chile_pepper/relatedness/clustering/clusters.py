from pandas import DataFrame, Series


class Clusters:
    def __init__(self):
        self._by_method_and_k: dict[tuple[str, int], Series] = {}

    def add(self, method: str, k: int, clusters: DataFrame) -> None:
        self._by_method_and_k[method, k] = clusters[f'K={k}']

    def of(self, method: str, k: int) -> Series:
        return self._by_method_and_k[method, k]

    def members(self, method: str, k: int, cluster: int) -> list[str]:
        clusters = self.of(method, k)

        return clusters.index[clusters == cluster].tolist()

    def of_variety(self, gbs_id: str) -> DataFrame:
        table = {method: {k: self.of(method, k)[gbs_id] for k in self.ks} for method in self.methods}

        return DataFrame(table).rename_axis('K')

    @property
    def methods(self) -> list[str]:
        return list(dict.fromkeys(method for method, _ in self._by_method_and_k))

    @property
    def ks(self) -> list[int]:
        return list(dict.fromkeys(k for _, k in self._by_method_and_k))
