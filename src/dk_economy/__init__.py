"""dk_economy: fetch, validate and analyse Danish economic data from Statistics Denmark."""

from dk_economy.api import fetch_table, parse_csv, to_series
from dk_economy.checks import Issue, check_series

__all__ = ["Issue", "check_series", "fetch_table", "parse_csv", "to_series"]

__version__ = "0.1.0"
