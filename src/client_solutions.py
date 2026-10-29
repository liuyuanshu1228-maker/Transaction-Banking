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


def assess_client(data, profile, as_of):
    as_of = date.fromisoformat(str(as_of))
    source = client_source(data, profile)
    window = str(as_of - timedelta(days=29))
    payments = [r for r in payment_rows(source, as_of)
                if r["account"] in profile.accounts and r["instructed"] >= window]
    measures = payment_metrics(payments)
    corridors = defaultdict(int)
    for row in payments:
        corridors[row["corridor"]] += row["instructed_usd_minor"]
    cross_currency = [r for r in payments if r["currency"] != r["account_currency"]]
    fx_volume = sum(r["instructed_usd_minor"] for r in cross_currency)
    projections = [r for r in forecast(source, as_of, Scenario(receipt_delay=5))
                   if r["account"] in profile.accounts]
    funding, buffers = defaultdict(int), 0
    rates = rate_index(source["fx"])
    for row in projections:
        funding[row["day"]] += convert(row["shortfall_minor"], row["currency"], "USD", as_of, rates)
        if row["day"] == projections[0]["day"]:
            buffers += convert(row["buffer_minor"], row["currency"], "USD", as_of, rates)
    collections = None
    if "SG" in profile.accounts:
        collections = reconciliation_summary(demo_receipts(source, as_of)[1])
    return dict(count=measures["count"], volume_minor=measures["volume_usd_minor"],
                fee_minor=measures["fees_usd_minor"], median_delay=measures["median_delay"],
                exceptions=sum(r["status"] != "settled" for r in payments),
                fx_volume_minor=fx_volume, fx_share=fx_volume / measures["volume_usd_minor"]
                if measures["volume_usd_minor"] else 0, corridors=dict(corridors),
                funding_path=dict(funding), peak_gap_minor=max(funding.values(), default=0),
                buffer_minor=buffers, collections=collections)


