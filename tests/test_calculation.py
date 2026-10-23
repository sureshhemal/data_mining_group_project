"""Calculation: run() returns the calculation, so get() can follow and return the result."""

from typing import Self

import pandas as pd
import pytest

from chile_pepper.calculation import Calculation


class Doubled(Calculation):
    def run(self, numbers: pd.DataFrame) -> Self:
        self._result = numbers * 2
        return self


def test_run_returns_the_calculation():
    calculation = Doubled()

    assert calculation.run(pd.DataFrame({'a': [1]})) is calculation


def test_get_returns_the_result_of_run():
    result = Doubled().run(pd.DataFrame({'a': [1]})).get()

    assert result['a'].tolist() == [2]


def test_get_before_run_says_to_run_first():
    with pytest.raises(RuntimeError, match=r'Doubled has no result yet: call run\(\) first'):
        Doubled().get()


def test_a_subclass_without_run_cannot_be_created():
    class NoRun(Calculation):
        pass

    with pytest.raises(TypeError, match='run'):
        NoRun()
