"""Analyse the Danish economy with official StatBank data.

Fetches five tables from api.statbank.dk, validates them, and writes charts
to docs/figures/. Run from the project root:

    python examples/analyze_denmark.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from statsmodels.tsa.filters.hp_filter import hpfilter  # noqa: E402

from dk_economy import check_series, fetch_table, to_series  # noqa: E402

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
EXPECTED_LAST_YEAR = date.today().year - 1  # latest full year
CHART_FROM_YEAR = 2020  # charts show data from this year onwards; statistics use the full history


def annual_gdp() -> pd.Series:
    # NAN1: GDP (B.1*g), chained 2020 prices, bn DKK
    frame = fetch_table("NAN1", {"TRANSAKT": ["B1GQK"], "PRISENHED": ["LAN_M"], "Tid": ["*"]})
    return to_series(frame).rename("GDP")


def annual_cpi() -> pd.Series:
    # PRIS8: consumer price index, annual average. The table's own base year is not 2015,
    # so rebase it to 2015 = 100 here.
    frame = fetch_table("PRIS8", {"TYPE": ["INDEKS"], "Tid": ["*"]})
    cpi = to_series(frame)
    return (cpi / cpi.loc[pd.Period("2015", freq="Y")] * 100).rename("CPI")


def annual_unemployment() -> pd.Series:
    # AUP02: unemployed in % of labour force, monthly; total region, age and sex
    frame = fetch_table("AUP02", {"OMRÅDE": ["000"], "ALDER": ["TOT"], "KØN": ["TOT"], "Tid": ["*"]})
    monthly = to_series(frame)
    by_year = monthly.groupby(monthly.index.year)
    # Keep complete years only: the latest year may have fewer than 12 months.
    yearly = by_year.mean()[by_year.count() == 12]
    yearly.index = pd.PeriodIndex(yearly.index.astype(str), freq="Y")
    return yearly.rename("Unemployment")


def annual_population() -> pd.Series:
    # BEF5: population on 1 January, all ages, both sexes, born in Denmark
    frame = fetch_table("BEF5", {"KØN": ["M", "K"], "ALDER": ["*"], "FODLAND": ["5100"], "Tid": ["*"]})
    return to_series(frame).rename("Population")


def annual_earnings() -> pd.Series:
    # LONS20: earnings per hour worked, all employees, all sectors, DKK
    frame = fetch_table(
        "LONS20",
        {
            "ARBF": ["TOT"],
            "SEKTOR": ["1000"],
            "AFLOEN": ["TIFA"],
            "LONGRP": ["LTOT"],
            "LØNMÅL": ["FORINKL"],
            "KØN": ["MOK"],
            "Tid": ["*"],
        },
    )
    return to_series(frame).rename("Earnings_DKK_per_hour")


def validate(gdp, cpi, unemployment, population, earnings) -> None:
    issues = []
    issues += check_series("GDP", gdp, 1, low=0, expected_last_year=EXPECTED_LAST_YEAR)
    issues += check_series("CPI", cpi, 1, low=0, expected_last_year=EXPECTED_LAST_YEAR)
    issues += check_series("Unemployment", unemployment, 1, low=0, high=100, expected_last_year=EXPECTED_LAST_YEAR)
    issues += check_series("Population", population, 1, low=0, expected_last_year=EXPECTED_LAST_YEAR)
    issues += check_series("Earnings", earnings, 1, low=0, expected_last_year=EXPECTED_LAST_YEAR)

    for issue in issues:
        print(f"[{issue.level.upper()}] {issue.message}")
    if any(issue.level == "error" for issue in issues):
        sys.exit("Data validation failed; no analysis was run.")


def line_with_trend(series: pd.Series, title: str, ylabel: str, filename: str) -> None:
    series = series[series.index.year >= CHART_FROM_YEAR]
    years = series.index.year.to_numpy(dtype=float)
    fit = sm.OLS(series.to_numpy(), sm.add_constant(years)).fit()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(series.index.to_timestamp(), series.to_numpy(), marker="o", markersize=4, label=series.name)
    ax.plot(series.index.to_timestamp(), fit.fittedvalues, linestyle="--", color="gray", label="Linear trend")
    ax.set(title=title, ylabel=ylabel)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=120)
    plt.close(fig)


def columns(series: pd.Series, title: str, ylabel: str, filename: str) -> None:
    series = series[series.index.year >= CHART_FROM_YEAR]
    colors = ["tab:green" if value >= 0 else "tab:red" for value in series.to_numpy()]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(series.index.to_timestamp(), series.to_numpy(), width=250, color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set(title=title, ylabel=ylabel)
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=120)
    plt.close(fig)


def scatter_with_fit(x: pd.Series, y: pd.Series, title: str, xlabel: str, ylabel: str, filename: str) -> None:
    """Fit on the full history; draw only the years from CHART_FROM_YEAR onwards."""
    fit = sm.OLS(y.to_numpy(), sm.add_constant(x.to_numpy())).fit()
    shown = x.index.year >= CHART_FROM_YEAR
    x_shown, y_shown = x[shown], y[shown]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(x_shown.to_numpy(), y_shown.to_numpy(), color="tab:blue")
    for period, x_value, y_value in zip(x_shown.index, x_shown.to_numpy(), y_shown.to_numpy(), strict=True):
        ax.annotate(str(period.year), (x_value, y_value), textcoords="offset points", xytext=(4, 4), fontsize=8)
    xs = np.linspace(x_shown.min(), x_shown.max(), 50)
    ax.plot(xs, fit.params[0] + fit.params[1] * xs, linestyle="--", color="gray",
            label=f"Fit (full history): {fit.params[1]:+.2f} pp per 1% of cycle (p = {fit.pvalues[1]:.3f})")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.axvline(0, color="black", linewidth=0.5)
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.legend(loc="upper right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=120)
    plt.close(fig)


def main() -> None:
    gdp = annual_gdp()
    cpi = annual_cpi()
    unemployment = annual_unemployment()
    population = annual_population()
    earnings = annual_earnings()
    validate(gdp, cpi, unemployment, population, earnings)

    # Growth trend: OLS on log GDP gives the average annual growth and its p-value.
    log_gdp = np.log(gdp.dropna())
    trend_fit = sm.OLS(log_gdp.to_numpy(), sm.add_constant(log_gdp.index.year.to_numpy(dtype=float))).fit()
    growth_pct = (np.exp(trend_fit.params[1]) - 1) * 100
    print(f"\nAverage GDP growth {log_gdp.index.year[0]}-{log_gdp.index.year[-1]}: "
          f"{growth_pct:.2f}% per year (p = {trend_fit.pvalues[1]:.4f})")

    # Business cycle: Hodrick-Prescott filter, lambda 6.25 is the usual value for annual data.
    cycle, _ = hpfilter(log_gdp, lamb=6.25)
    cycle_pct = (np.exp(cycle) - 1) * 100
    cycle_pct.name = "GDP_cycle_pct"

    inflation = cpi.pct_change().mul(100).rename("Inflation_pct")
    real_earnings = (earnings / cpi * 100).rename("Real_earnings_DKK_per_hour")

    # Relation between unemployment and the business cycle.
    both = pd.concat([cycle_pct, unemployment], axis=1).dropna()
    correlation = both.corr().iloc[0, 1]
    print(f"Correlation of GDP cycle with unemployment ({both.index.year[0]}-{both.index.year[-1]}): "
          f"{correlation:.2f}")

    FIGURES.mkdir(parents=True, exist_ok=True)
    columns(cycle_pct, "GDP business cycle (deviation from HP trend)", "%", "gdp_cycle.png")
    columns(inflation.dropna(), "Inflation (CPI, annual average)", "%", "inflation.png")
    line_with_trend(unemployment, "Unemployment rate, annual average", "%", "unemployment.png")
    line_with_trend(real_earnings.dropna(), "Real hourly earnings (deflated by CPI, 2015 = 100)", "DKK", "real_earnings.png")
    scatter_with_fit(
        both.iloc[:, 0],
        both.iloc[:, 1],
        "Unemployment vs GDP business cycle",
        "GDP cycle (% deviation from HP trend)",
        "Unemployment rate (%)",
        "unemployment_vs_cycle.png",
    )
    print(f"\nCharts saved to: {FIGURES}")


if __name__ == "__main__":
    main()
