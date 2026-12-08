"""StatBank API client: download tables, save raw CSV, and turn them into time series."""

from __future__ import annotations

import io
import json
import urllib.request
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd

API_URL = "https://api.statbank.dk/v1/data"
VALUE_COLUMN = "INDHOLD"
TIME_COLUMN = "TID"
TIMEOUT_SECONDS = 120


def fetch_csv_text(table_id: str, variables: Mapping[str, Sequence[str]]) -> str:
    """Download a table as CSV text. ``variables`` maps codes to value codes; ``["*"]`` means all."""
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
        return response.read().decode("utf-8-sig")


def save_raw(text: str, path: Path) -> Path:
    """Write the API response unchanged, so the source data can be inspected later."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def parse_csv(text: str) -> pd.DataFrame:
    """Parse the semicolon-separated CSV returned by the API.

    Missing values (".." in StatBank) become NaN in the value column.
    """
    frame = pd.read_csv(io.StringIO(text.lstrip("﻿")), sep=";", dtype=str)
    frame[VALUE_COLUMN] = pd.to_numeric(frame[VALUE_COLUMN], errors="coerce")
    return frame


def parse_period(label: str) -> pd.Period:
    """Convert a StatBank time label: '2021' (year), '2021Q1' (quarter) or '2021M01' (month)."""
    if label.isdigit():
        return pd.Period(label, freq="Y")
    if "Q" in label:
        year, quarter = label.split("Q")
        return pd.Period(f"{year}Q{quarter}", freq="Q")
    year, month = label.split("M")
    return pd.Period(f"{year}-{month}", freq="M")


def to_series(frame: pd.DataFrame) -> pd.Series:
    """Turn a table into a time-indexed series.

    Filter the other dimensions before calling this: values are summed over
    any dimension left in the frame, and empty sums stay NaN.
    """
    periods = pd.PeriodIndex([parse_period(label) for label in frame[TIME_COLUMN]])
    series = pd.Series(frame[VALUE_COLUMN].to_numpy(dtype=float), index=periods)
    return series.groupby(level=0).sum(min_count=1).sort_index()
