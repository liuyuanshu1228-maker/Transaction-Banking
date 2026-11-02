"""Illustrative client cost and separate provider economics, all in USD cents."""

import argparse
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path

from src.client_solutions import PROFILES, assess_client
from src.data_generation import AS_OF
from src.database import load
from src.payments import bps, rounded


@dataclass(frozen=True)
class Terms:
    fee_minor: int
    spread_bps: int
    reconciliation_minutes: int
    funding_days: int
    buffer_minor: int


@dataclass(frozen=True)
class Opportunity:
    monthly_volume: int
    ticket_minor: int
    fx_share_bps: int
    adoption_pct: int = 35
    prospects: int = 20
    labour_hour_minor: int = 3000
    cost_of_funds_bps: int = 400
    client_setup_minor: int = 50_000
    bank_implementation_minor: int = 2_500_000
    bank_service_month_minor: int = 7500
    bank_unit_cost_minor: int = 30


def default_case(metrics):
    count = metrics["count"]
    inputs = Opportunity(count, rounded(Decimal(metrics["volume_minor"]) / count) if count else 0,
                         round(metrics["fx_share"] * 10_000))
    buffer = metrics["buffer_minor"]
    return inputs, Terms(250, 45, 4, 5, buffer), Terms(175, 28, 2, 3, buffer)


