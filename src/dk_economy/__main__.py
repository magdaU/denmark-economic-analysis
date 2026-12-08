"""Command line entry point.

    python -m dk_economy fetch    download the indicators to data/raw/ (CSV + manifest.json)
    python -m dk_economy charts   build charts into charts/ and processed CSV into data/processed/
    python -m dk_economy          both, in that order
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from dk_economy.api import fetch_csv_text, save_raw
from dk_economy.charts import population_chart, source_note, two_panel
from dk_economy.indicators import INDICATORS, INDICATORS_BY_KEY
from dk_economy.processing import (
    age_shares,
    employees_all_industries,
    labour_status,
    level_series,
    load_csv,
    population_counts,
    population_total,
    yoy_growth,
)

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
CHART_DIR = ROOT / "charts"
MANIFEST = RAW_DIR / "manifest.json"


def raw_path(key: str) -> Path:
    return RAW_DIR / f"{key}.csv"


def fetch() -> None:
    """Download every indicator, save the raw CSV and record table and retrieval time in manifest.json."""
    manifest: dict[str, dict[str, str]] = {}
    for indicator in INDICATORS:
        retrieved = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
        text = fetch_csv_text(indicator.table, indicator.variables)
        path = save_raw(text, raw_path(indicator.key))
        manifest[indicator.key] = {"table": indicator.table, "unit": indicator.unit, "retrieved": retrieved}
        print(f"saved {path.relative_to(ROOT)}  ({indicator.table}, {indicator.unit})")
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"manifest saved to {MANIFEST.relative_to(ROOT)}")


def load_manifest() -> dict[str, dict[str, str]]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def save_processed(name: str, frame: pd.DataFrame) -> None:
    """Write a processed series to data/processed/<name>.csv, with the period as the first column."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / f"{name}.csv"
    frame.rename_axis("period").to_csv(path, float_format="%.2f")
    print(f"saved {path.relative_to(ROOT)}")


def footer(keys: list[str], latest: pd.Period, manifest: dict[str, dict[str, str]]) -> str:
    tables = sorted({manifest[key]["table"] for key in keys})
    retrieved = max(manifest[key]["retrieved"] for key in keys)
    return source_note(tables, latest, retrieved)


def charts() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    quarterly = INDICATORS_BY_KEY["gdp"].periods_per_year
    monthly = INDICATORS_BY_KEY["employees"].periods_per_year

    gdp = level_series(load_csv(raw_path("gdp")))
    consumption = level_series(load_csv(raw_path("consumption")))
    investment = level_series(load_csv(raw_path("investment")))
    employees = employees_all_industries(load_csv(raw_path("employees")))
    unemployment_rate = level_series(load_csv(raw_path("unemployment_rate")))
    unemployed = level_series(load_csv(raw_path("unemployed_persons")))
    population_frame = load_csv(raw_path("population"))
    total = population_total(population_frame)
    shares = age_shares(population_frame)

    for name, series, key, title, label in [
        ("gdp", gdp, "gdp", "Real GDP, 2021 onwards", "DKK billion (2020 prices)"),
        ("consumption", consumption, "consumption", "Household consumption, real", "DKK billion (2020 prices)"),
        ("investment", investment, "investment", "Gross fixed capital formation, real", "DKK billion (2020 prices)"),
    ]:
        growth = yoy_growth(series, quarterly)
        two_panel(
            series, growth, title=title, top_label=label, bottom_label="year-on-year growth (%)",
            path=CHART_DIR / f"{name}.png", bottom_as_bars=True,
            source=footer([key], series.index[-1], manifest),
        )
        save_processed(name, pd.DataFrame({"level": series, "yoy_growth_pct": growth}))

    growth = yoy_growth(employees, monthly)
    two_panel(
        employees, growth, title="Employees, all industries", top_label="persons",
        bottom_label="year-on-year growth (%)", path=CHART_DIR / "employment.png", bottom_as_bars=True,
        source=footer(["employees"], employees.index[-1], manifest),
    )
    save_processed("employment", pd.DataFrame({"level": employees, "yoy_growth_pct": growth}))

    labour_force = level_series(load_csv(raw_path("labour_force")))
    growth = yoy_growth(labour_force, quarterly)
    two_panel(
        labour_force, growth, title="Labour force, seasonally adjusted", top_label="thousand persons",
        bottom_label="year-on-year growth (%)", path=CHART_DIR / "labour_force.png", bottom_as_bars=True,
        source=footer(["labour_force"], labour_force.index[-1], manifest),
    )
    save_processed("labour_force", pd.DataFrame({"level": labour_force, "yoy_growth_pct": growth}))

    vacancies = level_series(load_csv(raw_path("job_vacancies")))
    unemployed_ilo = labour_status(load_csv(raw_path("labour_force")), "ILO-unemployed")
    # labour force table is in thousands of persons; vacancies are counted persons
    vacancies_per_100 = (vacancies / (unemployed_ilo * 1000) * 100).dropna()
    two_panel(
        vacancies, vacancies_per_100, title="Job vacancies and ILO-unemployed persons",
        top_label="number of vacancies (seasonally adjusted)",
        bottom_label="vacancies per 100 ILO-unemployed", path=CHART_DIR / "vacancies.png",
        bottom_as_bars=False, source=footer(["job_vacancies", "labour_force"], vacancies.index[-1], manifest),
    )
    save_processed(
        "vacancies",
        pd.DataFrame({
            "vacancies": vacancies,
            "ilo_unemployed_thousands": unemployed_ilo,
            "vacancies_per_100_unemployed": vacancies_per_100,
        }),
    )

    two_panel(
        unemployment_rate, unemployed, title="Registered unemployment",
        top_label="per cent of insured labour force", bottom_label="unemployed persons",
        path=CHART_DIR / "unemployment.png", bottom_as_bars=False,
        source=footer(["unemployment_rate", "unemployed_persons"], unemployment_rate.index[-1], manifest),
    )
    save_processed(
        "unemployment",
        pd.DataFrame({"rate_pct": unemployment_rate, "unemployed_persons": unemployed}),
    )

    population_chart(
        total, shares, title="Population, 2021 onwards", path=CHART_DIR / "population.png",
        source=footer(["population"], total.index[-1], manifest),
    )
    save_processed("population", population_counts(population_frame).assign(total=total).join(shares.add_suffix("_pct")))

    print(f"charts saved to {CHART_DIR.relative_to(ROOT)}/")


def main(argv: list[str] | None = None) -> int:
    command = (sys.argv[1:] if argv is None else argv)[:1] or ["all"]
    if command[0] in ("fetch", "all"):
        fetch()
    if command[0] in ("charts", "all"):
        charts()
    if command[0] not in ("fetch", "charts", "all"):
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
