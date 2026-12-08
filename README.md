# Denmark Economic Intelligence

Eight economic indicators for Denmark from Statistics Denmark's official StatBank API, from 2021 to the latest available period. The project downloads the data, saves it unchanged as CSV, builds PNG charts with pandas and Matplotlib, and checks the data quality with pytest.

No synthetic data is used. Every number comes from the API.

## Charts

| Indicator | Chart |
|---|---|
| GDP, real | ![GDP](charts/gdp.png) |
| Employment | ![Employment](charts/employment.png) |
| Labour force | ![Labour force](charts/labour_force.png) |
| Job vacancies vs unemployed | ![Vacancies](charts/vacancies.png) |
| Unemployment | ![Unemployment](charts/unemployment.png) |
| Household consumption, real | ![Consumption](charts/consumption.png) |
| Gross fixed capital formation, real | ![Investment](charts/investment.png) |
| Population and age structure | ![Population](charts/population.png) |

## Data sources

| Indicator | StatBank table | Unit | Frequency | Coverage in this project |
|---|---|---|---|---|
| GDP, real (B.1*g) | NKN1 | DKK billion, chained 2020 prices, not seasonally adjusted | Quarterly | 2021 Q1 to latest |
| Household consumption, real (P.31) | NKN1 | DKK billion, chained 2020 prices, not seasonally adjusted | Quarterly | 2021 Q1 to latest |
| Gross fixed capital formation, real (P.51g) | NKN1 | DKK billion, chained 2020 prices, not seasonally adjusted | Quarterly | 2021 Q1 to latest |
| Employees, all industries | LBESK101 | Persons, not seasonally adjusted | Monthly | 2021 M01 to latest |
| Job vacancies, all industries | LSK15 | Number of vacancies, seasonally adjusted | Quarterly | 2021 Q1 to latest |
| Labour force (employed + ILO-unemployed) | AKU100K | Thousand persons, seasonally adjusted | Quarterly | 2021 Q1 to latest |
| Registered unemployment rate | AUP03 | Per cent of insured labour force, provisional | Monthly | 2021 M01 to latest |
| Registered unemployed persons | AUF01 | Persons, provisional | Monthly | 2021 M01 to latest |
| Population by age | FOLK1A | Persons on the first day of the quarter | Quarterly | 2021 Q1 to latest |

Source: Statistics Denmark (Danmarks Statistik), StatBank API, https://api.statbank.dk/v1. Documentation: https://www.dst.dk/da/Statistik/hjaelp-til-statistikbanken/api

"Latest" means the last period published when the data was downloaded. Each chart footer shows the table, the latest period in the data and the retrieval time (UTC).

## Data files

- `data/raw/<indicator>.csv`: the API response, unchanged. `data/raw/manifest.json` records the table, unit and retrieval time for each file.
- `data/processed/<chart>.csv`: the series behind each chart, with the period in the first column, levels and year-on-year growth in per cent. Population also includes persons per age group and shares.

Age groups for the population chart: 0–14, 15–64 and 65+ years. The age groups add up to the total population.

## Method

- **Growth** is year-on-year: each quarter or month is compared with the same period a year earlier.
- **Unemployment** is the registered series (insured persons). It is not the labour force survey rate.
- Charts start in 2021. The growth panels start in 2022, because 2021 has no earlier year in the window.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Python 3.11 or newer is required.

## Usage

```bash
python -m dk_economy fetch    # download the eight tables to data/raw/
python -m dk_economy charts   # build the PNG charts in charts/
python -m dk_economy          # both steps
```

## Tests

```bash
pytest
```

- `tests/test_api.py` and `tests/test_checks.py` test parsing, period handling and quality checks on small inline examples.
- `tests/test_data_quality.py` runs the quality checks on the saved CSV files: no missing or duplicate periods, no negative values, coverage from 2021 to at least 2025, and age groups that add up to the total. These tests need the files in `data/raw/` and are skipped if they are missing.

## Project structure

```
src/dk_economy/
  indicators.py   the eight indicators: table, codes, unit, frequency
  api.py          StatBank client: request, save raw CSV, parse
  processing.py   pandas: load CSV, growth rates, age shares
  checks.py       data quality checks (missing values, duplicates, ranges, gaps)
  charts.py       matplotlib charts exported as PNG
  __main__.py     command line: fetch and charts
data/raw/         source CSV files exactly as returned by the API, plus manifest.json
data/processed/   CSV files with the series behind each chart
charts/           PNG charts used in this README
tests/            pytest tests
```

## License

See [LICENSE](LICENSE).
