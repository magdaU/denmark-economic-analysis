"""Data quality tests on the raw CSV files saved by `python -m dk_economy fetch`.

These tests read data/raw/ only, so they run offline once the data is fetched.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from dk_economy.checks import check_series
from dk_economy.indicators import INDICATORS, LATEST_YEAR_MIN, START_YEAR
from dk_economy.processing import (
    age_shares,
    employees_all_industries,
    level_series,
    load_csv,
    population_counts,
    population_total,
)

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


def raw_file(key: str) -> Path:
    path = RAW_DIR / f"{key}.csv"
    if not path.exists():
        pytest.skip(f"{path.name} not found: run `python -m dk_economy fetch` first")
    return path


def indicator_series(key: str) -> pd.Series:
    frame = load_csv(raw_file(key))
    if key == "employees":
        return employees_all_industries(frame)
    return level_series(frame)


LEVEL_INDICATORS = [indicator for indicator in INDICATORS if indicator.key != "population"]


@pytest.mark.parametrize("indicator", LEVEL_INDICATORS, ids=lambda indicator: indicator.key)
def test_givenRawCsv_whenChecked_thenNoErrors(indicator):
    # arrange
    series = indicator_series(indicator.key)

    # act
    issues = check_series(indicator.key, series, indicator.periods_per_year, low=0)

    # assert
    assert [issue.message for issue in issues if issue.level == "error"] == []


@pytest.mark.parametrize("indicator", LEVEL_INDICATORS, ids=lambda indicator: indicator.key)
def test_givenRawCsv_whenChecked_thenCoversStartYearToLatestYear(indicator):
    # arrange
    series = indicator_series(indicator.key)

    # act
    first_year, last_year = series.index.year.min(), series.index.year.max()

    # assert
    assert first_year == START_YEAR
    assert last_year >= LATEST_YEAR_MIN


def test_givenRawCsv_whenUnemploymentRateChecked_thenWithinZeroAndHundredPercent():
    # arrange
    series = indicator_series("unemployment_rate")

    # act
    issues = check_series("unemployment_rate", series, 12, low=0, high=100)

    # assert
    assert [issue.message for issue in issues if issue.level == "error"] == []


def test_givenRawCsv_whenPopulationChecked_thenNoErrors():
    # arrange
    frame = load_csv(raw_file("population"))
    total = population_total(frame)

    # act
    issues = check_series("population", total, 4, low=0)

    # assert
    assert [issue.message for issue in issues if issue.level == "error"] == []


def test_givenRawCsv_whenPopulationAgeGroupsSummed_thenEqualTotal():
    # arrange
    frame = load_csv(raw_file("population"))
    total = population_total(frame)
    counts = population_counts(frame)

    # act
    summed = counts.sum(axis=1)

    # assert
    pd.testing.assert_series_equal(summed, total, check_names=False, check_freq=False, atol=0.5)


def test_givenRawCsv_whenPopulationAgeSharesSummed_thenHundredPercent():
    # arrange
    frame = load_csv(raw_file("population"))
    shares = age_shares(frame)

    # act
    summed = shares.sum(axis=1)

    # assert
    assert (summed - 100).abs().max() < 1e-6
