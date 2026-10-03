import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from src.data_generation import DEFAULT_SEED, generate

DEFAULT_DB = Path("data/synthetic/treasury.sqlite")
SCHEMA = """
CREATE TABLE accounts(id TEXT PRIMARY KEY, region TEXT NOT NULL, currency TEXT NOT NULL,
    opening_minor INTEGER NOT NULL, buffer_minor INTEGER NOT NULL);
CREATE TABLE fx(day TEXT, currency TEXT, usd_ppm INTEGER NOT NULL CHECK(usd_ppm > 0),
    PRIMARY KEY(day, currency));
CREATE TABLE payments(id INTEGER PRIMARY KEY, account TEXT REFERENCES accounts(id), instructed TEXT NOT NULL,
    currency TEXT NOT NULL, principal_minor INTEGER NOT NULL CHECK(principal_minor > 0),
    destination TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('settled','failed','pending')),
    outcome_day TEXT, CHECK((status = 'pending') = (outcome_day IS NULL)));
CREATE TABLE cashflows(id INTEGER PRIMARY KEY, account TEXT REFERENCES accounts(id), day TEXT NOT NULL,
    amount_minor INTEGER NOT NULL);
CREATE TABLE scheduled(id INTEGER PRIMARY KEY, account TEXT REFERENCES accounts(id), known_on TEXT NOT NULL,
    due_on TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('receipt','supplier')),
    currency TEXT NOT NULL, amount_minor INTEGER NOT NULL CHECK(amount_minor > 0));
CREATE TABLE transfers(id INTEGER PRIMARY KEY, day TEXT NOT NULL, source TEXT REFERENCES accounts(id),
    target TEXT REFERENCES accounts(id), amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
    CHECK(source <> target));
"""


def populate(connection, seed=DEFAULT_SEED):
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    with connection:
        for table, rows in generate(seed).items():
            placeholders = ", ".join("?" for _ in rows[0])
            connection.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)


