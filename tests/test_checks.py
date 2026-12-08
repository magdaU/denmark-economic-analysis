import pandas as pd

from dk_economy.checks import check_series


def annual(values, first_year=2020):
    index = pd.PeriodIndex([str(first_year + i) for i in range(len(values))], freq="Y")
    return pd.Series(values, index=index, dtype=float)


def test_given_clean_series_when_check_series_then_no_issues_are_reported():
    # arrange
    series = annual([1.0, 2.0, 3.0], first_year=2020)

    # act
    issues = check_series("GDP", series, periods_per_year=1, low=0, expected_last_year=2022)

    # assert
    assert issues == []


def test_given_missing_value_when_check_series_then_error_is_reported():
    # arrange
    series = annual([1.0, float("nan"), 3.0])

    # act
    issues = check_series("GDP", series, periods_per_year=1)

    # assert
    assert [(issue.level, issue.message) for issue in issues] == [("error", "GDP: 1 missing value(s)")]


def test_given_value_below_lower_bound_when_check_series_then_error_is_reported():
    # arrange
    series = annual([1.0, -2.0, 3.0])

    # act
    issues = check_series("Unemployment", series, periods_per_year=1, low=0)

    # assert
    assert [issue.level for issue in issues] == ["error"]
    assert "below 0" in issues[0].message


def test_given_duplicate_period_when_check_series_then_error_is_reported():
    # arrange
    index = pd.PeriodIndex(["2020", "2020", "2021"], freq="Y")
    series = pd.Series([1.0, 2.0, 3.0], index=index)

    # act
    issues = check_series("CPI", series, periods_per_year=1)

    # assert
    assert any(issue.level == "error" and "duplicate" in issue.message for issue in issues)


def test_given_partial_middle_year_when_check_series_then_warning_names_the_year():
    # arrange
    index = pd.PeriodIndex(["2020-01", "2020-02", "2021-01", "2021-02"], freq="M")
    series = pd.Series([1.0, 2.0, 3.0, 4.0], index=index)
    # 2020 has two of twelve months, so it is incomplete; 2021 is the latest year and may be partial.

    # act
    issues = check_series("Unemployment", series, periods_per_year=12)

    # assert
    assert [(issue.level, issue.message) for issue in issues] == [
        ("warning", "Unemployment: incomplete years [2020]")
    ]


def test_given_data_ending_before_expected_when_check_series_then_warning_is_reported():
    # arrange
    series = annual([1.0, 2.0], first_year=2019)

    # act
    issues = check_series("Trade", series, periods_per_year=1, expected_last_year=2025)

    # assert
    assert [(issue.level, issue.message) for issue in issues] == [
        ("warning", "Trade: data ends in 2020, expected 2025")
    ]
