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


def compare_economics(inputs, baseline, proposed):
    for record in (inputs, baseline, proposed):
        if any(type(value) is not int or value < 0 for value in vars(record).values()):
            raise ValueError("Use nonnegative integer counts, USD cents, days, minutes and basis points.")
    if inputs.adoption_pct > 100 or max(inputs.fx_share_bps, inputs.cost_of_funds_bps,
                                        baseline.spread_bps, proposed.spread_bps) > 10_000:
        raise ValueError("Adoption and share or rate inputs exceed their supported ranges.")
    annual_count = inputs.monthly_volume * 12
    principal = annual_count * inputs.ticket_minor
    fx_principal = bps(principal, inputs.fx_share_bps)

    def client(terms, setup):
        capital = rounded(Decimal(principal) * terms.funding_days / 365)
        return dict(processing=annual_count * terms.fee_minor, fx=bps(fx_principal, terms.spread_bps),
                    reconciliation=rounded(Decimal(annual_count) * terms.reconciliation_minutes
                                           * inputs.labour_hour_minor / 60),
                    carrying=bps(capital, inputs.cost_of_funds_bps), setup=setup,
                    working_capital=capital, buffer=terms.buffer_minor)

    original, alternative = client(baseline, 0), client(proposed, inputs.client_setup_minor)
    cost_keys = ("processing", "fx", "reconciliation", "carrying", "setup")
    savings = sum(original[k] - alternative[k] for k in cost_keys)
    adopted = Decimal(inputs.prospects) * inputs.adoption_pct / 100
    revenue = rounded(adopted * (alternative["processing"] + alternative["fx"]))
    operating = rounded(adopted * (annual_count * inputs.bank_unit_cost_minor
                                  + 12 * inputs.bank_service_month_minor))
    recurring = revenue - operating
    return dict(baseline=original, proposed=alternative, client_savings_minor=savings, adopted=adopted,
                provider_revenue_minor=revenue, provider_operating_minor=operating,
                provider_upfront_minor=inputs.bank_implementation_minor,
                year_one_contribution_minor=recurring - inputs.bank_implementation_minor,
                payback_months=Decimal(inputs.bank_implementation_minor) * 12 / recurring if recurring > 0 else None)


