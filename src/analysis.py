"""Shared database, SQL and KPI helpers used by the notebooks and reports."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

from cleaning import clean_tb, load_raw

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "tb.db"


def build_db():
    countries, estimates, log = clean_tb(load_raw(ROOT / "data/raw/who_tb_data.csv"))
    with sqlite3.connect(DB) as con:
        countries.to_sql("countries", con, if_exists="replace", index=False)
        estimates.to_sql("tb_estimates", con, if_exists="replace", index=False)
    return countries, estimates, log


def queries():
    text = (ROOT / "sql/queries.sql").read_text()
    parts = re.split(r"^-- name: (\w+)\n", text, flags=re.M)[1:]
    return dict(zip(parts[::2], parts[1::2]))


def run(name):
    with sqlite3.connect(DB) as con:
        return pd.read_sql(queries()[name], con)


def full_table():
    if not DB.exists():
        build_db()
    with sqlite3.connect(DB) as con:
        return pd.read_sql("SELECT * FROM tb_estimates JOIN countries USING (iso3)", con)


def kpis(df, iso3=None, region=None):
    """KPIs for 2015 and 2023, population- or case-weighted."""
    if region:
        df = df[df.who_region == region]
    if iso3:
        df = df[df.iso3 == iso3]
    out = {}
    for year in (2015, 2023):
        d = df[df.year == year]
        cov = d.dropna(subset=["missed_cases"])
        out[year] = {
            "Incidence per 100k": 1e5 * d.incident_cases.sum() / d.population.sum(),
            "Treatment coverage %": 100 * (1 - cov.missed_cases.sum() / cov.incident_cases.sum()),
            "Missed cases": cov.missed_cases.sum(),
            "TB deaths": d.deaths.sum(),
            "Mortality per 100k": 1e5 * d.deaths.sum() / d.population[d.deaths.notna()].sum(),
        }
    t = pd.DataFrame(out)
    t["change_%"] = 100 * (t[2023] / t[2015] - 1)
    return t.round(1)
