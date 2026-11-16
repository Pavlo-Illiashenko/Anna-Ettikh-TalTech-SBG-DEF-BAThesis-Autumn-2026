"""
================================================================================
STEP 6.3: DOING BUSINESS
================================================================================

Downloads the World Bank's Doing Business indicators, every series, with their
full history. Doing Business was discontinued in 2021; its data run from about
2004 to 2019 (the year is the survey year of the report).

The series cover starting a business, construction permits, electricity,
registering property, getting credit, protecting minority investors, paying
taxes, trading across borders, enforcing contracts and resolving insolvency.
Anna used four "protecting minority investors" series (KEY_SERIES below):
extent of disclosure, corporate transparency, ownership and control, strength
of minority investor protection. Their old codes (IC.BUS.DISC.XQ and others)
no longer exist in the API; the live ones are PROT.MINOR.INV.*.

Cities. For some countries Doing Business measured more than one city, and the
API returns each city under the country's ISO3 code: the United States appears
as "United States", "New York" and "Los Angeles", China as "China", "Beijing"
and "Shanghai". Each row keeps its unit name, and the column national marks the
country-level row (unit name = the World Bank's country name, or the only unit
of that country). Taking whichever row comes first would mix cities and
countries.

Source: the World Bank API (api.worldbank.org/v2), source 1. The list of series
is taken from the API itself, so every series in the source is downloaded. One
request per series, all countries and years at once. Each reply is saved
unchanged, one JSON file per series, with the download time, and is not
requested again on a rerun (delete the file to refresh a series). The World
Bank country list (region, income group, aggregates) is saved the same way.

Reads:    nothing (World Bank API)
Produces: Output/6. Country-level data/6.3. Doing Business/<code>.json   (one raw reply per series)
          Output/6. Country-level data/6.3. Doing Business/indicators.json, countries.json
          Output/6. Country-level data/6.3. Doing Business.xlsx
          (sheets: Data - one row per country (or city) and year, one column per
           series; Indicators; Countries; Summary)
================================================================================
"""

import json
import os
import time
import pandas as pd
import requests

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
REPLIES_DIR = r"Output/6. Country-level data/6.3. Doing Business"
OUTPUT_PATH = r"Output/6. Country-level data/6.3. Doing Business.xlsx"

API = "https://api.worldbank.org/v2"
SOURCE = 1                  # World Bank source id: Doing Business
YEARS = "1960:2026"         # requested range; the World Bank returns what exists
PER_PAGE = 20000            # rows per reply page
PAUSE_SECONDS = 0.5         # between requests
RETRIES = 5                 # attempts per request on a network error
RETRY_WAIT_SECONDS = 30     # wait after a failed attempt, multiplied by the attempt number
TIMEOUT_SECONDS = 120

KEY_SERIES = ["PROT.MINOR.INV.EXT.BUS.DISC.010.XD",              # summary only: the four series Anna used
              "PROT.MINOR.INV.EXT.CORP.TRANP.XD.0010.DB1519",
              "PROT.MINOR.INV.EXT.OWNR.CONT.XD.0100.DB1519",
              "PROT.MINOR.INV.STRENG.MIN.INV.PROT.XD.010.DB0614"]

# ===========================================================================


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


def file_name(code):
    return code.replace("/", "_") + ".json"


# ---- download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
for name, url in [("countries.json", f"{API}/country"), ("indicators.json", f"{API}/source/{SOURCE}/indicators")]:
    path = os.path.join(REPLIES_DIR, name)
    if not os.path.exists(path):
        h, recs = get_all(url, {})
        save(path, {"downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "header": h, "records": recs})
with open(os.path.join(REPLIES_DIR, "indicators.json"), encoding="utf-8") as fh:
    codes = [i["id"] for i in json.load(fh)["records"]]
print(f"Series in source {SOURCE}: {len(codes)}")
missing_keys = [c for c in KEY_SERIES if c not in codes]
if missing_keys:
    raise ValueError(f"KEY_SERIES not in source {SOURCE}: {missing_keys}")
for k, code in enumerate(codes, 1):
    path = os.path.join(REPLIES_DIR, file_name(code))
    if os.path.exists(path):
        continue
    h, recs = get_all(f"{API}/country/all/indicator/{code}", {"date": YEARS, "source": SOURCE})
    save(path, {"code": code, "source": SOURCE, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                "header": h, "records": recs})
    if k % 20 == 0:
        print(f"  downloaded {k}/{len(codes)}", flush=True)
    time.sleep(PAUSE_SECONDS)

# ---- tables ----
with open(os.path.join(REPLIES_DIR, "countries.json"), encoding="utf-8") as fh:
    cl = json.load(fh)["records"]
countries = pd.DataFrame([{"iso3": c["id"], "iso2": c["iso2Code"], "country": c["name"],
                           "region": c["region"]["value"], "income_group": c["incomeLevel"]["value"],
                           "is_aggregate": c["region"]["value"] == "Aggregates"} for c in cl])
aggregates = set(countries.iso3[countries.is_aggregate])
wb_name = dict(zip(countries.iso3, countries.country))

long, meta = [], []
for code in codes:
    with open(os.path.join(REPLIES_DIR, file_name(code)), encoding="utf-8") as fh:
        d = json.load(fh)
    recs = [x for x in d["records"] if x.get("value") is not None]
    for x in recs:
        long.append({"iso3": x["countryiso3code"], "unit": x["country"]["value"], "year": int(x["date"]),
                     "code": code, "value": x["value"]})
    iso3s = {x["countryiso3code"] for x in recs if x["countryiso3code"] not in aggregates}
    years = sorted({int(x["date"]) for x in recs})
    meta.append({"code": code, "name": d["records"][0]["indicator"]["value"] if d["records"] else None,
                 "world_bank_last_updated": d["header"].get("lastupdated"), "downloaded_utc": d["downloaded_utc"],
                 "values": len(recs), "countries": len(iso3s),
                 "first_year": years[0] if years else None, "last_year": years[-1] if years else None,
                 "years": len(years)})
long = pd.DataFrame(long)
meta = pd.DataFrame(meta)
data = (long.pivot_table(index=["iso3", "unit", "year"], columns="code", values="value", aggfunc="first")
        .reindex(columns=codes).reset_index())
units_per_country = data.groupby("iso3").unit.transform("nunique")
data.insert(2, "national", (data.unit == data.iso3.map(wb_name)) | (units_per_country == 1))
data.insert(3, "is_aggregate", data.iso3.isin(aggregates))
data = data.sort_values(["is_aggregate", "iso3", "national", "unit", "year"],
                        ascending=[True, True, False, True, True]).reset_index(drop=True)

nat = data[data.national & ~data.is_aggregate]
cities = data[~data.national & ~data.is_aggregate][["iso3", "unit"]].drop_duplicates()
no_national = sorted(set(data.iso3[~data.is_aggregate]) - set(nat.iso3))
by_year = nat.groupby("year")[KEY_SERIES].count().rename(columns=lambda c: f"countries: {c}").reset_index()
print(f"\nData: {len(data):,} rows (unit x year); {nat.iso3.nunique()} countries with a national row; "
      f"{len(cities)} city rows in {cities.iso3.nunique()} countries; aggregates: {data[data.is_aggregate].iso3.nunique()}")
print("Cities:", ", ".join(f"{r.unit} ({r.iso3})" for r in cities.itertuples()))
if no_national:
    print("Countries without a national row (check):", no_national)
print(f"Years: {data.year.min()}-{data.year.max()}")
print("\nKey series (Anna's four):")
print(meta[meta.code.isin(KEY_SERIES)][["code", "name", "countries", "first_year", "last_year"]].to_string(index=False))
print("\nCountries with a national value, by year:")
print(by_year.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    data.to_excel(xl, sheet_name="Data", index=False)
    meta.to_excel(xl, sheet_name="Indicators", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    by_year.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
