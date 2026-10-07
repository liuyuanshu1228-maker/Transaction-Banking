from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generation import AS_OF, START
from src.database import DEFAULT_DB, load
from src.forecasting import compare, forecast
from src.payments import payment_metrics, payment_rows
from src.recommendations import recommendations
from src.scenarios import CONSERVATIVE, Scenario
from src.treasury import consolidate, daily_balances

PAGES = ("Executive Overview", "Payment Analytics", "Liquidity Forecast", "Scenario Lab",
         "Business Recommendations")
COLORS = ["#087f8c", "#304a80", "#d06735", "#7458a5"]


def usd(minor):
    return f"USD {minor / 100:,.2f}"


@st.cache_data
def portfolio(database_revision):
    return load(DEFAULT_DB if database_revision else None)


