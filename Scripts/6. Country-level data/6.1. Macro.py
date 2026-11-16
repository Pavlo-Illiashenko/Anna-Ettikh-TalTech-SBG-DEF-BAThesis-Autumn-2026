"""
================================================================================
STEP 6.1: MACRO
================================================================================

Downloads country-level macroeconomic series from the World Bank (World
Development Indicators), with their full history (from 1960 where available),
for every country and region the World Bank reports.

Which series: the Input table (Macro indicators.xlsx). It starts with the three
Anna used - GDP per capita in current US dollars, real GDP growth, consumer
price inflation - and a series is added by adding a row.

Anna's script (07_country_vars.py) kept only the latest year of each series
between 2018 and 2025 for each country. Here every year is kept, so the value
of any year (or an average over years) can be chosen later, and a panel is
possible.

Source: the World Bank API (api.worldbank.org/v2), one request per series, all
countries and years at once. Each reply is saved unchanged, one JSON file per
series, with the download time, and is not requested again on a rerun (delete
the file to refresh a series). The World Bank country list (region, income
group, and whether a row is an aggregate such as "World" or "Euro area") is
saved the same way.

Countries are identified by the ISO3 code; the World Bank's country name is
kept next to it. Matching firms to countries happens in a later step.

Reads:    Input/6. Country-level data/Macro indicators.xlsx   (sheet Indicators)
Produces: Output/6. Country-level data/6.1. Macro/<code>.json   (one raw reply per series)
          Output/6. Country-level data/6.1. Macro/countries.json
          Output/6. Country-level data/6.1. Macro.xlsx
          (sheets: Data - one row per country and year, one column per series;
           Indicators; Countries; Summary)
================================================================================
"""

import json
import os
import time
import pandas as pd
import requests

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
INDICATORS_PATH = r"Input/6. Country-level data/Macro indicators.xlsx"
REPLIES_DIR = r"Output/6. Country-level data/6.1. Macro"
OUTPUT_PATH = r"Output/6. Country-level data/6.1. Macro.xlsx"

API = "https://api.worldbank.org/v2"
YEARS = "1960:2026"         # requested range; the World Bank returns what exists
PER_PAGE = 20000            # rows per reply page
PAUSE_SECONDS = 0.5         # between requests
RETRIES = 5                 # attempts per request on a network error
RETRY_WAIT_SECONDS = 30     # wait after a failed attempt, multiplied by the attempt number
TIMEOUT_SECONDS = 120

# ===========================================================================

indicators = pd.read_excel(INDICATORS_PATH, sheet_name="Indicators")
print(f"Series: {len(indicators)} ({INDICATORS_PATH})")


def get_all(url, params):
    """Every page of a World Bank API reply: (first page header, list of records)."""
    records, page, header = [], 1, None
    while True:
        for attempt in range(1, RETRIES + 1):
            try:
                r = requests.get(url, params={**params, "format": "json", "per_page": PER_PAGE, "page": page},
                                 verify=CERTIFICATE_PATH, timeout=TIMEOUT_SECONDS)
                j = r.json()
                if not (isinstance(j, list) and len(j) == 2):
                    raise ValueError(f"unexpected reply: {str(j)[:150]}")
                break
            except Exception as e:
                print(f"  {url} page {page}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
                if attempt == RETRIES:
                    raise
                time.sleep(RETRY_WAIT_SECONDS * attempt)
        header = header or j[0]
        records += j[1] or []
        if page >= int(j[0].get("pages") or 1):
            return header, records
        page += 1
        time.sleep(PAUSE_SECONDS)


def save(path, d):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False)
    os.replace(tmp, path)


# ---- download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
countries_path = os.path.join(REPLIES_DIR, "countries.json")
if not os.path.exists(countries_path):
    h, recs = get_all(f"{API}/country", {})
    save(countries_path, {"downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "header": h, "records": recs})
for r in indicators.itertuples():
    path = os.path.join(REPLIES_DIR, r.code + ".json")
    if os.path.exists(path):
        print(f"  {r.code}: already saved")
        continue
    h, recs = get_all(f"{API}/country/all/indicator/{r.code}", {"date": YEARS, "source": int(r.source)})
    save(path, {"code": r.code, "source": int(r.source), "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                "header": h, "records": recs})
    print(f"  {r.code}: {len(recs):,} rows (World Bank last updated {h.get('lastupdated')})", flush=True)
    time.sleep(PAUSE_SECONDS)

# ---- tables ----
with open(countries_path, encoding="utf-8") as fh:
    cl = json.load(fh)["records"]
countries = pd.DataFrame([{"iso3": c["id"], "iso2": c["iso2Code"], "country": c["name"],
                           "region": c["region"]["value"], "income_group": c["incomeLevel"]["value"],
                           "is_aggregate": c["region"]["value"] == "Aggregates"} for c in cl])
aggregates = set(countries.iso3[countries.is_aggregate])

long, meta = [], []
for r in indicators.itertuples():
    with open(os.path.join(REPLIES_DIR, r.code + ".json"), encoding="utf-8") as fh:
        d = json.load(fh)
    recs = [x for x in d["records"] if x.get("value") is not None]
    name = d["records"][0]["indicator"]["value"] if d["records"] else r.name
    for x in recs:
        long.append({"iso3": x["countryiso3code"], "country": x["country"]["value"], "year": int(x["date"]),
                     "code": r.code, "value": x["value"]})
    years = [int(x["date"]) for x in recs if x["countryiso3code"] not in aggregates]
    meta.append({"code": r.code, "name": name, "source": d["source"],
                 "world_bank_last_updated": d["header"].get("lastupdated"), "downloaded_utc": d["downloaded_utc"],
                 "values": len(recs),
                 "countries": len({x["countryiso3code"] for x in recs if x["countryiso3code"] not in aggregates}),
                 "first_year": min(years) if years else None, "last_year": max(years) if years else None})
long = pd.DataFrame(long)
meta = pd.DataFrame(meta)
data = (long.pivot_table(index=["iso3", "country", "year"], columns="code", values="value", aggfunc="first")
        .reindex(columns=list(indicators.code)).reset_index())
data.insert(2, "is_aggregate", data.iso3.isin(aggregates))
data = data.sort_values(["is_aggregate", "iso3", "year"]).reset_index(drop=True)

countries_only = data[~data.is_aggregate]
by_year = (countries_only.groupby("year")[list(indicators.code)].count()
           .rename(columns=lambda c: f"countries: {c}").reset_index())
print("\n" + meta[["code", "name", "values", "countries", "first_year", "last_year"]].to_string(index=False))
print(f"\nData: {len(data):,} rows (country x year), {countries_only.iso3.nunique()} countries "
      f"and {data[data.is_aggregate].iso3.nunique()} aggregates")
print("Countries with a value, selected years:")
print(by_year[by_year.year.isin([1960, 1980, 2000, 2010, 2020, 2023, 2024, 2025])].to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    data.to_excel(xl, sheet_name="Data", index=False)
    meta.to_excel(xl, sheet_name="Indicators", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    by_year.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
