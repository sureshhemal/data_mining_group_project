"""Savable: save() writes get() to the file of its output, and returns the object so get() can follow."""

from typing import Self

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable


def one_variety() -> pd.DataFrame:
    return pd.DataFrame({'GBS001': [1.0]}, index=pd.Index(['GBS001'], name='GBS id'))


class Fixed(Savable):
    """Savable on its own: a result that is simply there, no calculation."""

    output = Output.IBS_SIMILARITY

    def get(self) -> pd.DataFrame:
        return one_variety()


class Doubled(Calculation, Savable):
    output = Output.IBS_SIMILARITY

    def run(self, numbers: pd.DataFrame) -> Self:
        self._result = numbers * 2
        return self


def test_save_writes_the_result_to_its_output_and_returns_the_object(capsys):
    savable = Fixed()

    assert savable.save() is savable

    path = config.PROCESSED_DATA_DIR / 'ibs_similarity.csv'
    assert path.read_text(encoding='utf-8-sig').splitlines() == ['GBS id,GBS001', 'GBS001,1.0']
    assert f'saved to {path}' in capsys.readouterr().out


def test_with_a_calculation_the_whole_chain_saves_and_gives_the_result():
    result = Doubled().run(one_variety()).save().get()

    path = config.PROCESSED_DATA_DIR / 'ibs_similarity.csv'
    assert path.read_text(encoding='utf-8-sig').splitlines() == ['GBS id,GBS001', 'GBS001,2.0']
    assert result.loc['GBS001', 'GBS001'] == 2.0


def test_without_save_nothing_is_written():
    Doubled().run(one_variety()).get()

    assert not (config.PROCESSED_DATA_DIR / 'ibs_similarity.csv').exists()


def test_save_before_run_says_to_run_first():
    with pytest.raises(RuntimeError, match=r'Doubled has no result yet: call run\(\) first'):
        Doubled().save()


def test_a_subclass_without_output_cannot_be_created():
    class NoOutput(Calculation, Savable):
        def run(self, numbers: pd.DataFrame) -> Self:
            return self

    with pytest.raises(TypeError, match='output'):
        NoOutput()


def test_savable_listed_before_calculation_cannot_be_created():
    class WrongOrder(Savable, Calculation):
        output = Output.IBS_SIMILARITY

        def run(self, numbers: pd.DataFrame) -> Self:
            return self

    # Savable's get() comes first and has no body, so the class is still abstract
    with pytest.raises(TypeError, match='get'):
        WrongOrder()
