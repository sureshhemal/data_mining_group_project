import typer

from chile_pepper.cli.pipeline.anomaly_detection import AnomalyDetection
from chile_pepper.cli.pipeline.clustering import Clustering
from chile_pepper.cli.pipeline.evaluation import Evaluation
from chile_pepper.cli.pipeline.pca import Pca
from chile_pepper.cli.pipeline.preprocessing import Preprocessing
from chile_pepper.cli.pipeline.relatedness import Relatedness
from chile_pepper.datasets.dataset import Dataset
from chile_pepper.datasets.loader import DatasetLoader, Datasets


class Analyze:
    def __init__(self):
        self.loader = DatasetLoader()

    def run(self):
        datasets = self._load()

        genotypes = Preprocessing().run(datasets.genotypes)
        ibs_matrix = Relatedness().run(genotypes)
        pca_coordinates = Pca().run(genotypes)
        clusters = Clustering().run(genotypes, ibs_matrix)
        Evaluation().run(ibs_matrix, clusters)
        AnomalyDetection().run(genotypes, ibs_matrix, pca_coordinates, clusters)

    def _load(self) -> Datasets:
        typer.echo('loading')
        try:
            datasets = self.loader.load_all()
        except FileNotFoundError as error:
            typer.echo(str(error))
            raise typer.Exit(code=1) from None

        for dataset in Dataset:
            rows, columns = datasets[dataset].shape
            typer.echo(f'  {dataset.value:16s} {rows:6d} rows × {columns} columns')

        return datasets
