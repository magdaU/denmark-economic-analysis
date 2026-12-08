import pandas as pd
from pytest import approx

from dk_economy.api import parse_csv, to_series
from dk_economy.api import parse_period


def test_given_csv_with_bom_and_missing_value_when_parse_csv_then_each_column_is_mapped_correctly():
    # arrange
    text = "﻿TRANSAKT;PRISENHED;TID;INDHOLD\nB.1*g;2020-prices;1966;760.0\nB.1*g;2020-prices;1967;..\n"

    # act
    frame = parse_csv(text)

    # assert
    assert list(frame.columns) == ["TRANSAKT", "PRISENHED", "TID", "INDHOLD"]
    assert frame["TRANSAKT"].tolist() == ["B.1*g", "B.1*g"]
    assert frame["PRISENHED"].tolist() == ["2020-prices", "2020-prices"]
    assert frame["TID"].tolist() == ["1966", "1967"]
    assert frame["INDHOLD"].iloc[0] == approx(760.0)
    assert pd.isna(frame["INDHOLD"].iloc[1])


def test_given_year_label_when_parse_period_then_returns_yearly_period():
    # arrange
    label = "2020"

    # act
    period = parse_period(label)

    # assert
    assert period == pd.Period("2020", freq="Y")


def test_given_month_label_when_parse_period_then_returns_monthly_period():
    # arrange
    label = "2021M11"

    # act
    period = parse_period(label)

    # assert
    assert period == pd.Period("2021-11", freq="M")


def test_given_two_values_for_same_period_when_to_series_then_they_are_summed():
    # arrange
    frame = pd.DataFrame({"TID": ["2020", "2020", "2021"], "INDHOLD": [1.5, 2.5, 4.0]})

    # act
    series = to_series(frame)

    # assert
    assert list(series.index) == [pd.Period("2020", freq="Y"), pd.Period("2021", freq="Y")]
    assert series.iloc[0] == approx(4.0)
    assert series.iloc[1] == approx(4.0)


def test_given_only_missing_values_for_period_when_to_series_then_period_stays_nan():
    # arrange
    frame = pd.DataFrame({"TID": ["2020"], "INDHOLD": [float("nan")]})

    # act
    series = to_series(frame)

    # assert
    assert pd.isna(series.iloc[0])
