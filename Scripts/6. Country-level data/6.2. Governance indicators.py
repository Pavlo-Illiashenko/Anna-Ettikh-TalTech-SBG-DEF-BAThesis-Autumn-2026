"""
================================================================================
STEP 6.2: GOVERNANCE INDICATORS
================================================================================

Downloads the Worldwide Governance Indicators (World Bank), every series, with
their full history: 1996 to the latest year (1996-2002 every other year, then
yearly), for every country and territory covered.

Six dimensions, each with six series:
  CC  Control of Corruption           GE  Government Effectiveness
  PV  Political Stability             RL  Rule of Law
  RQ  Regulatory Quality              VA  Voice and Accountability
  .EST     governance estimate (about -2.5 to +2.5)
  .SC      governance score (0-100)
  .SC_LB   lower bound of the 90% confidence interval of the score
  .SC_UB   upper bound
  .SE      standard error of the estimate
  .SR      number of sources behind it
Anna used one series, control of corruption (GOV_WGI_CC.EST), latest year only.
The older code CC.EST is archived; the live codes are GOV_WGI_* in source 3.

Source: the World Bank API (api.worldbank.org/v2), source 3. The list of series
is taken from the API itself, so every series in the source is downloaded. One
request per series, all countries and years at once. Each reply is saved
unchanged, one JSON file per series, with the download time, and is not
requested again on a rerun (delete the file to refresh a series). The World
Bank country list (region, income group, aggregates) is saved the same way.

Some territories (Anguilla, for example) come with an empty ISO3 code; they are
kept under their name.

Reads:    nothing (World Bank API)
Produces: Output/6. Country-level data/6.2. Governance indicators/<code>.json   (one raw reply per series)
          Output/6. Country-level data/6.2. Governance indicators/indicators.json, countries.json
          Output/6. Country-level data/6.2. Governance indicators.xlsx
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
REPLIES_DIR = r"Output/6. Country-level data/6.2. Governance indicators"
OUTPUT_PATH = r"Output/6. Country-level data/6.2. Governance indicators.xlsx"

API = "https://api.worldbank.org/v2"
SOURCE = 3                  # World Bank source id: Worldwide Governance Indicators
YEARS = "1960:2026"         # requested range; the World Bank returns what exists
PER_PAGE = 20000            # rows per reply page
PAUSE_SECONDS = 0.5         # between requests
RETRIES = 5                 # attempts per request on a network error
RETRY_WAIT_SECONDS = 30     # wait after a failed attempt, multiplied by the attempt number
TIMEOUT_SECONDS = 120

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
for k, code in enumerate(codes, 1):
    path = os.path.join(REPLIES_DIR, file_name(code))
    if os.path.exists(path):
        continue
    h, recs = get_all(f"{API}/country/all/indicator/{code}", {"date": YEARS, "source": SOURCE})
    save(path, {"code": code, "source": SOURCE, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                "header": h, "records": recs})
    print(f"  {k}/{len(codes)} {code}: {len(recs):,} rows (World Bank last updated {h.get('lastupdated')})", flush=True)
    time.sleep(PAUSE_SECONDS)

# ---- tables ----
with open(os.path.join(REPLIES_DIR, "countries.json"), encoding="utf-8") as fh:
    cl = json.load(fh)["records"]
countries = pd.DataFrame([{"iso3": c["id"], "iso2": c["iso2Code"], "country": c["name"],
                           "region": c["region"]["value"], "income_group": c["incomeLevel"]["value"],
                           "is_aggregate": c["region"]["value"] == "Aggregates"} for c in cl])
aggregates = set(countries.iso3[countries.is_aggregate])

long, meta = [], []
for code in codes:
    with open(os.path.join(REPLIES_DIR, file_name(code)), encoding="utf-8") as fh:
        d = json.load(fh)
    recs = [x for x in d["records"] if x.get("value") is not None]
    for x in recs:
        long.append({"iso3": x["countryiso3code"], "country": x["country"]["value"], "year": int(x["date"]),
                     "code": code, "value": x["value"]})
    places = {(x["countryiso3code"], x["country"]["value"]) for x in recs if x["countryiso3code"] not in aggregates}
    years = sorted({int(x["date"]) for x in recs})
    meta.append({"code": code, "name": d["records"][0]["indicator"]["value"] if d["records"] else None,
                 "world_bank_last_updated": d["header"].get("lastupdated"), "downloaded_utc": d["downloaded_utc"],
                 "values": len(recs), "countries": len(places),
                 "first_year": years[0] if years else None, "last_year": years[-1] if years else None,
                 "years": len(years)})
long = pd.DataFrame(long)
meta = pd.DataFrame(meta)
data = (long.pivot_table(index=["iso3", "country", "year"], columns="code", values="value", aggfunc="first")
        .reindex(columns=codes).reset_index())
data.insert(2, "is_aggregate", data.iso3.isin(aggregates))
data = data.sort_values(["is_aggregate", "country", "year"]).reset_index(drop=True)

countries_only = data[~data.is_aggregate]
est = [c for c in codes if c.endswith(".EST")]
by_year = (countries_only.groupby("year")[est].count().rename(columns=lambda c: f"countries: {c}").reset_index())
print("\n" + meta[["code", "values", "countries", "first_year", "last_year", "years"]].to_string(index=False))
print(f"\nData: {len(data):,} rows (country x year), {len(countries_only[['iso3', 'country']].drop_duplicates())} "
      f"countries and territories, {data[data.is_aggregate].iso3.nunique()} aggregates")
print("Countries with an estimate, by year:")
print(by_year.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    data.to_excel(xl, sheet_name="Data", index=False)
    meta.to_excel(xl, sheet_name="Indicators", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    by_year.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
