"""Automated data quality checks for time series."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Issue:
    level: str  # "error" stops the analysis, "warning" is reported only
    message: str


def check_series(
    name: str,
    series: pd.Series,
    periods_per_year: int,
    low: float | None = None,
    high: float | None = None,
    expected_last_year: int | None = None,
) -> list[Issue]:
    """Check a series for missing values, duplicates, out-of-range values and gaps."""
    if series.empty:
        return [Issue("error", f"{name}: no data")]

    issues: list[Issue] = []
    missing = int(series.isna().sum())
    if missing:
        issues.append(Issue("error", f"{name}: {missing} missing value(s)"))
    if series.index.duplicated().any():
        issues.append(Issue("error", f"{name}: duplicate periods"))

    values = series.dropna()
    if low is not None and (values < low).any():
        issues.append(Issue("error", f"{name}: values below {low}"))
    if high is not None and (values > high).any():
        issues.append(Issue("error", f"{name}: values above {high}"))

    last_year = int(series.index.year.max())
    counts = values.groupby(values.index.year).size()
    incomplete = [int(year) for year, count in counts.items() if count != periods_per_year and year != last_year]
    if incomplete:
        issues.append(Issue("warning", f"{name}: incomplete years {incomplete}"))
    if expected_last_year is not None and last_year < expected_last_year:
        issues.append(Issue("warning", f"{name}: data ends in {last_year}, expected {expected_last_year}"))
    return issues
