"""Reusable cleaning for the WHO tuberculosis burden data."""
from pathlib import Path

import numpy as np
import pandas as pd

RENAME = {
    "g_whoregion": "who_region", "c_cdr": "coverage_pct",
    "c_newinc_100k": "notified_100k", "cfr": "case_fatality_ratio",
    "e_inc_100k": "incidence_100k", "e_inc_num": "incident_cases",
    "e_mort_100k": "mortality_100k", "e_mort_num": "deaths",
    "e_mort_exc_tbhiv_100k": "mortality_hivneg_100k",
    "e_mort_exc_tbhiv_num": "deaths_hivneg",
    "e_mort_tbhiv_100k": "mortality_hivpos_100k",
    "e_mort_tbhiv_num": "deaths_hivpos", "e_pop_num": "population",
}


def clean_tb(raw: pd.DataFrame):
    """Return (countries, estimates, log). The input is not modified."""
    log = []

    def note(step, rows, decision):
        log.append({"step": step, "rows_affected": int(rows), "decision": decision})

    df = raw.copy()
    text = df.select_dtypes(include=["object", "string"]).columns
    for col in text:
        stripped = df[col].str.strip()
        note(f"trim whitespace: {col}", (stripped != df[col]).sum(), "Strip leading and trailing spaces")
        df[col] = stripped

    quoted = df["iso2"].str.contains("'", na=False)
    df.loc[quoted, "iso2"] = df.loc[quoted, "iso2"].str.replace("'", "", regex=False)
    note("remove quotes from iso2", quoted.sum(), "Namibia's code NA arrives wrapped in quotes")

    before = len(df)
    df = df.drop_duplicates(subset=["iso3", "year"])
    note("drop duplicate country-years", before - len(df), "Grain is one row per country per year")

    df = df.rename(columns=RENAME)
    df["report_date"] = pd.to_datetime(df["year"].astype(str) + "-12-31").dt.strftime("%Y-%m-%d")
    note("add report_date", len(df), "Annual data: dated 31 December of the reporting year")

    over = df["coverage_pct"] > 100
    df["coverage_over_100"] = over.astype(int)
    note("flag coverage above 100%", over.sum(),
         "Kept: notifications can exceed estimated incidence; capped only when computing missed cases")

    for col in ["coverage_pct", "mortality_100k", "case_fatality_ratio", "notified_100k"]:
        note(f"missing {col}", df[col].isna().sum(), "Left as missing; not imputed, to avoid inventing estimates")

    capped = df["coverage_pct"].clip(upper=100)
    df["missed_cases"] = np.round(df["incident_cases"] * (1 - capped / 100))
    note("derive missed_cases", df["missed_cases"].notna().sum(), "incident_cases x (1 - min(coverage, 100) / 100)")

    countries = (df.sort_values("year").groupby("iso3", as_index=False)
                   .agg(country=("country", "last"), iso2=("iso2", "last"), who_region=("who_region", "last")))
    estimates = (df.drop(columns=["country", "iso2", "who_region", "iso_numeric"])
                   .sort_values(["iso3", "year"]).reset_index(drop=True))
    return countries, estimates, pd.DataFrame(log)


def load_raw(path):
    # "NA" marks a missing value everywhere except iso2, where it means Namibia
    cols = pd.read_csv(path, nrows=0).columns
    na = {c: [""] if c == "iso2" else ["", "NA"] for c in cols}
    return pd.read_csv(path, keep_default_na=False, na_values=na)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    c, e, log = clean_tb(load_raw(root / "data/raw/who_tb_data.csv"))
    print(log.to_string(index=False))
    print(len(c), "countries,", len(e), "country-years")
