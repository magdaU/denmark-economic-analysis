"""Fetch tables from the official Statistics Denmark StatBank API (api.statbank.dk)."""

from __future__ import annotations

import io
import json
import urllib.request
from collections.abc import Mapping, Sequence

import pandas as pd

API_URL = "https://api.statbank.dk/v1/data"
VALUE_COLUMN = "INDHOLD"
TIME_COLUMN = "TID"
TIMEOUT_SECONDS = 60


def parse_csv(text: str) -> pd.DataFrame:
    """Parse the semicolon-separated CSV returned by the API.

    Missing values (".." in StatBank) become NaN in the value column.
    """
    frame = pd.read_csv(io.StringIO(text.lstrip("﻿")), sep=";", dtype=str)
    frame[VALUE_COLUMN] = pd.to_numeric(frame[VALUE_COLUMN], errors="coerce")
    return frame


def fetch_table(table_id: str, variables: Mapping[str, Sequence[str]]) -> pd.DataFrame:
    """Download a table. ``variables`` maps variable codes to value codes; ``["*"]`` means all."""
    body = {
        "table": table_id,
        "format": "CSV",
        "lang": "en",
        "variables": [{"code": code, "values": list(values)} for code, values in variables.items()],
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return parse_csv(response.read().decode("utf-8"))


def parse_period(label: str) -> pd.Period:
    """Convert a StatBank time label: '2020' (year) or '2020M01' (month)."""
    if label.isdigit():
        return pd.Period(label, freq="Y")
    year, month = label.split("M")
    return pd.Period(f"{year}-{month}", freq="M")


def to_series(frame: pd.DataFrame) -> pd.Series:
    """Turn a fetched table into a time-indexed series.

    Filter the other dimensions before calling this: values are summed over
    any dimension left in the frame (e.g. sex or age), and empty sums stay NaN.
    """
    periods = pd.PeriodIndex([parse_period(label) for label in frame[TIME_COLUMN]])
    series = pd.Series(frame[VALUE_COLUMN].to_numpy(dtype=float), index=periods)
    return series.groupby(level=0).sum(min_count=1).sort_index()
