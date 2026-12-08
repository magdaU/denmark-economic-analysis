"""The six indicators: StatBank table, variable codes, unit and frequency.

Each indicator is saved as data/raw/<key>.csv exactly as the API returned it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

ALL = "*"  # StatBank wildcard: all values of a variable
START_YEAR = 2021
LATEST_YEAR_MIN = 2025  # data must reach at least this year (staleness check)

NATIONAL_ACCOUNTS = {"PRISENHED": ["LKV_M"], "SÆSON": ["N"], "Tid": [ALL]}


@dataclass(frozen=True)
class Indicator:
    key: str
    name: str
    table: str
    variables: dict[str, list[str]] = field(hash=False)
    unit: str
    periods_per_year: int  # 4 = quarterly, 12 = monthly


INDICATORS: tuple[Indicator, ...] = (
    Indicator(
        key="gdp",
        name="Gross domestic product, real",
        table="NKN1",
        variables={"TRANSAKT": ["B1GQK"], **NATIONAL_ACCOUNTS},
        unit="DKK billion, chained 2020 prices, not seasonally adjusted",
        periods_per_year=4,
    ),
    Indicator(
        key="consumption",
        name="Household consumption, real",
        table="NKN1",
        variables={"TRANSAKT": ["P31S14D"], **NATIONAL_ACCOUNTS},
        unit="DKK billion, chained 2020 prices, not seasonally adjusted",
        periods_per_year=4,
    ),
    Indicator(
        key="investment",
        name="Gross fixed capital formation, real",
        table="NKN1",
        variables={"TRANSAKT": ["P51GD"], **NATIONAL_ACCOUNTS},
        unit="DKK billion, chained 2020 prices, not seasonally adjusted",
        periods_per_year=4,
    ),
    Indicator(
        key="employees",
        name="Employees, all industries",
        table="LBESK101",
        variables={"BRANCHE1020": ["A-V"], "Tid": [ALL]},
        unit="persons, not seasonally adjusted",
        periods_per_year=12,
    ),
    Indicator(
        key="labour_force",
        name="Labour force (employed + ILO-unemployed)",
        table="AKU100K",
        variables={"BESKSTATUS": ["BESTOT", "AKUL"], "Tid": [ALL]},
        unit="thousand persons, seasonally adjusted",
        periods_per_year=4,
    ),
    Indicator(
        key="job_vacancies",
        name="Job vacancies, all industries",
        table="LSK15",
        variables={"BRANCHEDB2520": ["A-V"], "ENHED": ["LS"], "SÆSON": ["10"], "Tid": [ALL]},
        unit="number of vacancies, seasonally adjusted",
        periods_per_year=4,
    ),
    Indicator(
        key="unemployment_rate",
        name="Registered unemployment rate",
        table="AUP03",
        variables={"OMRÅDE": ["000"], "ALDER": ["TOT"], "KØN": ["TOT"], "AKASSE": ["TOT"], "Tid": [ALL]},
        unit="per cent of insured labour force, provisional",
        periods_per_year=12,
    ),
    Indicator(
        key="unemployed_persons",
        name="Registered unemployed persons",
        table="AUF01",
        variables={
            "OMRÅDE": ["000"],
            "YDELSESTYPE": ["TOT"],
            "AKASSE": ["TOT"],
            "ALDER": ["TOT"],
            "KØN": ["TOT"],
            "Tid": [ALL],
        },
        unit="persons, provisional",
        periods_per_year=12,
    ),
    Indicator(
        key="population",
        name="Population by age group",
        table="FOLK1A",
        variables={"OMRÅDE": ["000"], "KØN": ["TOT"], "ALDER": [ALL], "CIVILSTAND": ["TOT"], "Tid": [ALL]},
        unit="persons on the first day of the quarter",
        periods_per_year=4,
    ),
)

INDICATORS_BY_KEY = {indicator.key: indicator for indicator in INDICATORS}
