"""Turn saved StatBank CSV files into the series used for analysis and charts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from dk_economy.api import parse_csv, to_series
from dk_economy.indicators import START_YEAR

AGE_TOTAL_LABEL = "Age, total"
AGE_GROUPS = {"0-14": (0, 14), "15-64": (15, 64), "65+": (65, 200)}


def load_csv(path: Path) -> pd.DataFrame:
    """Read a raw CSV file saved by the fetch step."""
    return parse_csv(path.read_text(encoding="utf-8"))


def level_series(frame: pd.DataFrame, start_year: int = START_YEAR) -> pd.Series:
    """Time series of a table with a single value per period, from ``start_year`` onwards."""
    series = to_series(frame)
    return series[series.index.year >= start_year]


def yoy_growth(series: pd.Series, periods_per_year: int) -> pd.Series:
    """Year-on-year growth in per cent: compares each period with the same period a year earlier."""
    return series.pct_change(periods=periods_per_year) * 100


def population_total(frame: pd.DataFrame, start_year: int = START_YEAR) -> pd.Series:
    """Total population per quarter."""
    return level_series(frame[frame["ALDER"] == AGE_TOTAL_LABEL], start_year)


def population_counts(frame: pd.DataFrame, start_year: int = START_YEAR) -> pd.DataFrame:
    """Population per age group in persons, per quarter. The three groups add up to the total."""
    single_ages = frame[frame["ALDER"] != AGE_TOTAL_LABEL].copy()
    single_ages["age"] = single_ages["ALDER"].str.extract(r"^(\d+)")[0].astype(int)
    counts = {
        group: level_series(single_ages[single_ages["age"].between(low, high)], start_year)
        for group, (low, high) in AGE_GROUPS.items()
    }
    return pd.DataFrame(counts)


def age_shares(frame: pd.DataFrame, start_year: int = START_YEAR) -> pd.DataFrame:
    """Share of the total population in each age group, in per cent, per quarter."""
    counts = population_counts(frame, start_year)
    total = population_total(frame, start_year)
    return counts.div(total, axis=0) * 100


def employees_all_industries(frame: pd.DataFrame, start_year: int = START_YEAR) -> pd.Series:
    """Employees in all industries (the table's 'A-V' total)."""
    return level_series(frame[frame["BRANCHE1020"].str.startswith("A-V")], start_year)


def labour_status(frame: pd.DataFrame, status: str, start_year: int = START_YEAR) -> pd.Series:
    """Persons with one labour force status, e.g. 'Employed' or 'ILO-unemployed', in thousands."""
    return level_series(frame[frame["BESKSTATUS"] == status], start_year)
