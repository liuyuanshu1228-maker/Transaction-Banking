from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

FX_SPREAD_BPS = 35
WIRE_FEE_BPS = 8
WIRE_FIXED_MINOR = 1800
DOMESTIC_FIXED_MINOR = 300


def rounded(value):
    return int(Decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


