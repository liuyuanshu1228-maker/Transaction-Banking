from collections import defaultdict
from csv import DictReader
from datetime import date
from decimal import Decimal
from pathlib import Path

from src.forecasting import HORIZON, forecast
from src.payments import convert, rate_index, rounded
from src.scenarios import BASELINE, Scenario

SNAPSHOT = date(2026, 11, 16)
FX_CURRENCIES = ("CNY", "HKD", "SGD")
POLICY = "Fed target midpoint"
PAYMENTS = "Wholesale credits within one business day"
FX_UNITS = {f"USD/{currency}": f"{currency} per USD" for currency in FX_CURRENCIES}
UNITS = {POLICY: "Percent per year", PAYMENTS: "Percent of measured payments", **FX_UNITS}
OBSERVATIONS = Path(__file__).resolve().parents[1] / "data/market/observations.csv"


def published_observations(cutoff, path=OBSERVATIONS):
    cutoff = date.fromisoformat(str(cutoff))
    rows = []
    seen = set()
    with Path(path).open(newline="", encoding="utf-8") as source:
        for row in DictReader(source):
            series = row["series"]
            value = Decimal(row["value"])
            published = date.fromisoformat(row["published_on"])
            period = row["observed_on"]
            observed = date(int(period), 1, 1) if series == PAYMENTS else date.fromisoformat(period)
            key = (series, period)
            if (key in seen or UNITS.get(series) != row["unit"] or not value.is_finite()
                or value <= 0 or observed > published or not row["source_url"].startswith("https://")):
                raise ValueError(f"Invalid or duplicate market observation {key}")
            seen.add(key)
            if published <= cutoff:
                rows.append(dict(row, value=value))
    return sorted(rows, key=lambda row: (row["series"], row["observed_on"]))


