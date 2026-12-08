# Denmark Economic Intelligence

Eight economic indicators for Denmark from Statistics Denmark's official StatBank API, from 2021 to the latest available period. The project downloads the data, saves it unchanged as CSV, builds PNG charts with pandas and Matplotlib, and checks the data quality with pytest.

No synthetic data is used. Every number comes from the API.

## Charts

### GDP, real

<img src="charts/gdp.png" alt="GDP" width="600">

GDP was 3.2% higher in 2026 Q3 than a year earlier. Year-on-year declines are rare: only 2022 Q4 and 2023 Q3.

### Household consumption, real

<img src="charts/consumption.png" alt="Consumption" width="600">

Consumption fell year on year for eight quarters (2022 Q2 to 2024 Q1) and has grown since.

### Gross fixed capital formation (investment), real

<img src="charts/investment.png" alt="Investment" width="600">

The most volatile series. It fell year on year in 8 of 19 quarters, most recently in 2026 Q3 (−2.3%).

### Employees, all industries

<img src="charts/employment.png" alt="Employment" width="600">

3.11 million employees in September 2026, 0.9% more than a year earlier. Growth is slowing.

### Labour force, seasonally adjusted

<img src="charts/labour_force.png" alt="Labour force" width="600">

3.16 million in 2026 Q3, 0.8% above a year earlier.

### Registered unemployment

<img src="charts/unemployment.png" alt="Unemployment" width="600">

3.3% in October 2026 (provisional). It peaked at 5.5% in February 2021 and was lowest at 2.5% in October 2022.

### Job vacancies and ILO-unemployed persons

<img src="charts/vacancies.png" alt="Vacancies" width="600">

23 vacancies per 100 unemployed in 2026 Q3, down from a peak of 55 in 2022 Q2.

### Population and age structure

<img src="charts/population.png" alt="Population" width="600">

6.04 million on 1 October 2026. The 65+ share rose to 21.3%, and the 0–14 share fell to 15.3%.

## Conclusions

- Growth continues: GDP +3.2% year on year in 2026 Q3.
- Labour demand is falling from its 2022 peak.
- Unemployment is low.
- The population is ageing.

## Reading the charts

- The top panel shows the level. The bottom panel shows year-on-year growth in per cent, or a second series.
- **Green bars** are growth at or above zero. **Red bars** are negative growth: the value is lower than in the same quarter or month a year earlier. For example, real GDP fell in 2022 Q4 and 2023 Q3, while consumption fell in several quarters from 2022 to 2024.
- The unemployment and vacancy charts use lines, not bars, so there is no colour coding there.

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
- `data/processed/<chart>.csv`: the series behind each chart, with the period in the first column, levels and year-on-year growth in per cent. Population also includes persons per age group and shares. Values are rounded to two decimals.

Age groups for the population chart: 0–14, 15–64 and 65+ years. The age groups add up to the total population.

## Data completeness

Every series has all its periods from 2021 up to the latest one, with no missing values. The only incomplete year is 2026, which was still in progress when the data was downloaded on 8 December 2026:

| Series | Latest period | 2026 coverage |
|---|---|---|
| GDP, household consumption, investment | 2026 Q3 | 3 of 4 quarters |
| Labour force, job vacancies | 2026 Q3 | 3 of 4 quarters |
| Employees | 2026 September | 9 of 12 months |
| Registered unemployment rate and unemployed persons | 2026 October | 10 of 12 months |
| Population | 2026 Q4 | all 4 quarters |

Other limits:
- The registered unemployment rate and unemployed persons are marked **provisional** by Statistics Denmark. Recent months may be revised.
- The vacancy ratio (vacancies per 100 ILO-unemployed) can only be calculated up to 2026 Q3, because that is the latest quarter in both source tables.
- 2026 covers only part of the year. Quarter-on-same-quarter growth is still valid for the quarters that exist, but a full-year 2026 total or average cannot be computed yet.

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

## Architecture

Data flows in one direction, in three steps:

```mermaid
flowchart LR
    API[StatBank API] -->|indicators.py: table and codes| FETCH[api.py: fetch and save]
    FETCH --> RAW[(data/raw/*.csv + manifest.json)]
    RAW -->|processing.py: parse, filter, growth| PROC[(data/processed/*.csv)]
    PROC --> CHARTS[charts.py: PNG with source footer]
    RAW --> CHARTS
    RAW --> TESTS[tests/: data quality]
```

- **Fetch** (`api.py`, `indicators.py`): each indicator is defined once, with its table, variable codes, unit and frequency. The raw response is saved unchanged, so every later step can be rerun offline.
- **Process** (`processing.py`): pure pandas functions turn raw CSV into series (filtering, summing over categories, year-on-year growth, age shares). No network access.
- **Present** (`charts.py`, `__main__.py`): matplotlib draws the charts, and the processed series are written to CSV. The footer reads the table and retrieval time from `manifest.json`.
- **Verify** (`checks.py`, `tests/`): quality checks run on the saved data, so a broken download is caught without re-fetching.

`__main__.py` only connects these steps: `fetch`, `charts`, or both.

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

## Possible extensions

- **Gap check in data quality:** `checks.py` does not yet flag missing periods inside a series. Data is complete today, but a gap would silently shift year-on-year growth.
- **Trade:** exports and imports are not included. The annual table ends in 2021, so a quarterly table would be needed.
- **Earnings and real wages:** an earlier version used annual earnings deflated by CPI. This needs a current table and a price index.
- **Scheduled refresh:** a GitHub Actions job could run `fetch` and `charts` after each StatBank release and open a pull request with the new data.
- **Chart tests:** the charts are checked by eye only. Tests could check the footer text and that every PNG is created.
- **Cycle analysis:** the trend and cycle analysis from the earlier version (Hodrick–Prescott filter, regression) was removed to keep the project simple. It could return as a separate module.
- **Job search channels:** no StatBank table describes how people found jobs. This would need a survey source outside the API.

## License

See [LICENSE](LICENSE).
