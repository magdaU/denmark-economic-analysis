# dk-economy

Minimal Python project for analysing the Danish economy with official data from
Statistics Denmark (Danmarks Statistik). It fetches tables from the StatBank API,
checks their quality automatically, and writes trend and cycle charts.

## What it analyses (annual data)

| Indicator | StatBank table | Notes |
|---|---|---|
| GDP, real | `NAN1` | chained 2020 prices, bn DKK |
| Inflation (CPI) | `PRIS8` | annual average, rebased to 2015 = 100 |
| Unemployment | `AUP02` | monthly, total, averaged per year |
| Population | `BEF5` | 1 January, both sexes, all ages, born in Denmark |
| Earnings | `LONS20` | DKK per hour worked, all employees |

Trade is not included yet: the annual trade table `SITC5R4Y` ends in 2021.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -e ".[dev]"
```

## Run

```bash
pytest                              # tests
python examples/analyze_denmark.py  # fetch, validate, analyse, chart
```

The script stops if validation finds an error (missing values, duplicates, values out of range).
Warnings, such as a table that ends before the expected year, are printed and the analysis continues.

## Output

Charts are written to `reports/figures/`:
- `gdp_cycle.png`: GDP deviation from its Hodrick-Prescott trend (business cycle)
- `inflation.png`: annual inflation
- `unemployment.png`: unemployment with linear trend
- `real_earnings.png`: real hourly earnings with linear trend

The console shows the average GDP growth rate with its p-value, and the correlation between the GDP cycle and unemployment.

## Structure

```
src/dk_economy/api.py       StatBank API client and table-to-series conversion
src/dk_economy/checks.py    automated data quality checks
examples/analyze_denmark.py the analysis
tests/                      unit tests (no network access needed)
```

## Source

Data: [Statistics Denmark, StatBank](https://www.statbank.dk/). API: https://api.statbank.dk/v1
