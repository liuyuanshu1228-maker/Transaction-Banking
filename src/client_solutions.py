"""Derive fictional client advisory metrics from reproducible treasury records."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

from src.database import load
from src.forecasting import forecast
from src.payments import convert, payment_metrics, payment_rows, rate_index
from src.scenarios import Scenario
from src.virtual_accounts import demo_receipts, reconciliation_summary


@dataclass(frozen=True)
class Profile:
    name: str
    industry: str
    accounts: tuple[str, ...]
    need: str


PROFILES = (
    Profile("Harbor Components", "Multinational importer/exporter", ("CN", "HK", "SG"),
            "Coordinate USD supplier payments, local cash buffers and industrial collections."),
    Profile("Jade Disbursements", "High-volume domestic payments", ("HK",),
            "Process domestic payouts and resolve payment exceptions."),
    Profile("Meridian Services", "Multi-currency regional operator", ("CN", "SG"),
            "Monitor regional liquidity and reconcile incoming customer receipts."),
)


def client_source(data, profile):
    if profile != PROFILES[1]:
        return data if profile == PROFILES[0] else load(seed=44)
    source = load(seed=43)
    instructions = []
    for payment in source["payments"]:
        if payment["account"] != "HK" or payment["currency"] != "HKD":
            continue
        principal, remainder = divmod(payment["principal_minor"], 20)
        for index in range(20):
            instructions.append(dict(payment, id=len(instructions) + 1,
                                     principal_minor=principal + (index < remainder)))
    return dict(source, payments=instructions,
                scheduled=[r for r in source["scheduled"] if r["account"] == "HK" and r["currency"] == "HKD"],
                transfers=[])


