"""Step 7 - country-level predictors from the World Bank API.

Pavlo's design specifies GDP, GDP growth, inflation and control of corruption.
Note: the widely-cited WGI code `CC.EST` has been archived and no longer
resolves through the API; the live code is `GOV_WGI_CC.EST` under source 3.

Takes the most recent non-null year per country within WINDOW, and records
which year that was, so the cross-section documents its own vintage.
"""
import time
import warnings
import pandas as pd
import requests
import config

warnings.filterwarnings("ignore")

WINDOW = "2018:2025"
INDICATORS = {
    "control_of_corruption": ("GOV_WGI_CC.EST", 3),
    "gdp_per_capita_usd":    ("NY.GDP.PCAP.CD", None),
    "gdp_growth_pct":        ("NY.GDP.MKTP.KD.ZG", None),
    "inflation_cpi_pct":     ("FP.CPI.TOTL.ZG", None),
}
BASE = "https://api.worldbank.org/v2"


def _fetch(code, source):
    params = {"format": "json", "per_page": 20000, "date": WINDOW}
    if source:
        params["source"] = source
    r = requests.get(f"{BASE}/country/all/indicator/{code}", params=params, timeout=90)
    j = r.json()
    if not (isinstance(j, list) and len(j) == 2 and j[1]):
        raise RuntimeError(f"{code}: unexpected response {str(j)[:160]}")
    rows = [{"iso3": d["countryiso3code"], "country_wb": d["country"]["value"],
             "year": int(d["date"]), "value": d["value"]}
            for d in j[1] if d["value"] is not None and d["countryiso3code"]]
    return pd.DataFrame(rows)


def _latest(df):
    return (df.sort_values("year")
              .groupby("iso3", as_index=False)
              .last())


def countries():
    """ISO2 -> ISO3 crosswalk, aggregates dropped."""
    r = requests.get(f"{BASE}/country", params={"format": "json", "per_page": 400},
                     timeout=60)
    j = r.json()
    return pd.DataFrame([
        {"iso2": d["iso2Code"], "iso3": d["id"], "country_wb": d["name"],
         "region_wb": d["region"]["value"], "income": d["incomeLevel"]["value"]}
        for d in j[1] if d["region"]["value"] != "Aggregates"])


def build():
    out = countries()
    for name, (code, source) in INDICATORS.items():
        df = _latest(_fetch(code, source))[["iso3", "value", "year"]]
        df.columns = ["iso3", name, f"{name}_year"]
        out = out.merge(df, on="iso3", how="left")
        print(f"  {name:24s} {code:18s} "
              f"{out[name].notna().sum():3d}/{len(out)} countries")
        time.sleep(0.4)
    out.to_csv(config.OUTPUT_DIR / "country_vars.csv", index=False)
    return out


def report(df):
    print(f"\ncountries: {len(df)}")
    cols = list(INDICATORS)
    print(f"complete on all four: {df[cols].notna().all(axis=1).sum()}")
    yrs = [c for c in df.columns if c.endswith("_year")]
    print("\nvintage (most recent year used):")
    for c in yrs:
        vc = df[c].value_counts().sort_index()
        print(f"  {c:30s} {dict(vc.astype(int))}")


if __name__ == "__main__":
    report(build())
