import argparse
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from src.data_generation import AS_OF
from src.database import load
from src.forecasting import compare, forecast
from src.payments import DOMESTIC_FIXED_MINOR, FX_SPREAD_BPS, WIRE_FEE_BPS, WIRE_FIXED_MINOR
from src.payments import payment_metrics, payment_rows
from src.recommendations import recommendations
from src.scenarios import CONSERVATIVE
from src.treasury import consolidate, daily_balances

DISCLOSURE = "Synthetic Data — Educational Portfolio Demonstration"
SHEETS = ("Executive Summary", "Accounts", "Payments", "Daily Balances", "Liquidity Forecast",
          "Scenario Comparison", "Assumptions")
NAVY = "152741"
TEAL = "087F8C"
SLATE = "466079"
PAPER = "F2F6F8"


def write_table(ws, headers, rows, money=(), percents=()):
    ws.append(headers)
    for row in rows:
        ws.append(row)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = TEAL
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 32
    for row in ws.iter_rows(min_row=2):
        if row[0].row % 2 == 0:
            for cell in row:
                cell.fill = PatternFill("solid", fgColor=PAPER)
        for cell in row:
            if isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool):
                if cell.column - 1 in money:
                    cell.number_format = '#,##0.00;[Red](#,##0.00);0.00'
                elif cell.row in percents and cell.column == 2:
                    cell.number_format = "0.0%"
    for index, column in enumerate(ws.columns, 1):
        width = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[get_column_letter(index)].width = min(max(14, width + 3), 104)


def write_records(ws, rows):
    keys = list(rows[0])
    money = {i for i, key in enumerate(keys) if key.endswith("_minor")}
    headers = [key.removesuffix("_minor").replace("_", " ").title().replace("Usd", "USD") for key in keys]
    values = ([row[key] / 100 if i in money else row[key] for i, key in enumerate(keys)] for row in rows)
    write_table(ws, headers, values, money=money)


