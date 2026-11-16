"""
================================================================================
STEP 8.10: INSTITUTIONS
================================================================================

Adds the country-level institution variables to every firm of the TTM sample:
  Control of corruption   Worldwide Governance Indicators (6.2), GOV_WGI_CC.EST:
                          estimate, about -2.5 to +2.5, higher = cleaner
  Disclosure index        Doing Business (6.3), PROT.MINOR.INV.EXT.BUS.DISC.010.XD:
                          extent of disclosure, 0-10; national row only (for
                          the United States "United States", not "New York")
These are the two Anna used (her hypotheses H1 and H2a).

For each:
  last   the value of the latest year with one, up to LAST_YEAR (2025); the
         year is kept. Control of corruption: 2025 where published, else back
         to EARLIEST_LAST (2023). Disclosure: Doing Business ended with the 2019
         survey, so its last value is 2019.
  avg5   mean over the five years ending at the last year of the series with
         data (control of corruption 2021-2025, disclosure 2015-2019), at least
         MIN_YEARS_AVG5 of the five years.
Not transformed.

Matching. By the ISO3 code of 7.1; where the data have no row under that code,
by the World Bank name kept in 7.1: the governance indicators list Taiwan
("Taiwan, China") without an ISO3 code.

Reads:    Output/8. TTM sample/8.8. Other firm-level variables.xlsx      (sheet Firms: symbol, iso3, country)
          Output/6. Country-level data/6.2. Governance indicators.xlsx   (sheet Data)
          Output/6. Country-level data/6.3. Doing Business.xlsx          (sheet Data)
Produces: Output/8. TTM sample/8.10. Institutions.xlsx
          (sheets: Firms - one row per firm; Countries - one row per country
           of the sample; Summary)
================================================================================
"""

import pandas as pd

# ============================== CONFIGURATION ==============================

FIRMS_PATH = r"Output/8. TTM sample/8.8. Other firm-level variables.xlsx"
WGI_PATH = r"Output/6. Country-level data/6.2. Governance indicators.xlsx"
DOING_BUSINESS_PATH = r"Output/6. Country-level data/6.3. Doing Business.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.10. Institutions.xlsx"

LAST_YEAR = 2025            # last complete year before the end of the twelve months
EARLIEST_LAST = 2023        # control of corruption: LAST_YEAR, or the latest year back to this one
MIN_YEARS_AVG5 = 4          # five-year average needs at least this many years

CORRUPTION = "GOV_WGI_CC.EST"
DISCLOSURE = "PROT.MINOR.INV.EXT.BUS.DISC.010.XD"

# ===========================================================================

firms = pd.read_excel(FIRMS_PATH, sheet_name="Firms")[["symbol", "yahoo_name", "iso3", "country", "weight_pct"]]
wgi = pd.read_excel(WGI_PATH, sheet_name="Data", usecols=["iso3", "country", "is_aggregate", "year", CORRUPTION])
db = pd.read_excel(DOING_BUSINESS_PATH, sheet_name="Data", usecols=["iso3", "unit", "national", "is_aggregate", "year",
                                                                    DISCLOSURE])
wgi = wgi[~wgi.is_aggregate]
db = db[db.national & ~db.is_aggregate].rename(columns={"unit": "country"})
print(f"Firms: {len(firms):,} ({FIRMS_PATH})")
print(f"Control of corruption: {wgi.year.min()}-{wgi.year.max()} ({WGI_PATH}); "
      f"disclosure: {db[db[DISCLOSURE].notna()].year.min()}-{db[db[DISCLOSURE].notna()].year.max()} ({DOING_BUSINESS_PATH})")


def summarise(d, code, earliest_last):
    """One row per place: last value and its year, five-year average ending at the series' last year."""
    d = d[d[code].notna() & (d.year <= LAST_YEAR)]
    series_last = d.year.max()
    rows = []
    for (iso3, name), g in d.groupby(["iso3", "country"], dropna=False):
        g = g.set_index("year")[code].sort_index()
        recent = g[g.index >= (earliest_last if earliest_last else series_last - 4)]
        five = g[(g.index > series_last - 5) & (g.index <= series_last)]
        rows.append({"iso3": iso3, "name": name,
                     "last": recent.iloc[-1] if len(recent) else None,
                     "last_year": int(recent.index[-1]) if len(recent) else None,
                     "avg5": five.mean() if len(five) >= MIN_YEARS_AVG5 else None})
    return pd.DataFrame(rows), series_last


cc, cc_last = summarise(wgi, CORRUPTION, EARLIEST_LAST)
disc, disc_last = summarise(db, DISCLOSURE, None)
print(f"Five-year windows: control of corruption {cc_last - 4}-{cc_last}, disclosure {disc_last - 4}-{disc_last}")


def match(table, prefix):
    by_iso3 = table.dropna(subset=["iso3"]).set_index("iso3")
    by_name = table.set_index("name")
    rows = []
    for f in firms.itertuples():
        if f.iso3 in by_iso3.index:
            r, how = by_iso3.loc[f.iso3], "ISO3"
        elif f.country in by_name.index:
            r, how = by_name.loc[f.country], "World Bank name"
        else:
            r, how = None, "not in data"
        rows.append({"symbol": f.symbol, f"{prefix}_match": how,
                     f"{prefix}_last": None if r is None else r["last"],
                     f"{prefix}_last_year": None if r is None else r["last_year"],
                     f"{prefix}_avg5": None if r is None else r["avg5"]})
    return pd.DataFrame(rows)


out = firms.merge(match(cc, "corruption"), on="symbol").merge(match(disc, "disclosure"), on="symbol")
var_cols = ["corruption_last", "corruption_avg5", "disclosure_last", "disclosure_avg5"]

countries = (out.groupby(["iso3", "country"], dropna=False)
             .agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"),
                  corruption_match=("corruption_match", "first"), corruption_last=("corruption_last", "first"),
                  corruption_last_year=("corruption_last_year", "first"), corruption_avg5=("corruption_avg5", "first"),
                  disclosure_match=("disclosure_match", "first"), disclosure_last=("disclosure_last", "first"),
                  disclosure_last_year=("disclosure_last_year", "first"), disclosure_avg5=("disclosure_avg5", "first"))
             .reset_index().sort_values("weight_pct", ascending=False))

w = out.weight_pct
items = [("firms in the TTM sample", out.symbol.notna())]
items += [(f"with {c}", out[c].notna()) for c in var_cols]
items += [(f"corruption last value from {y}", out.corruption_last_year == y) for y in [2023, 2024, 2025]]
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in items], columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))
for p in ["corruption", "disclosure"]:
    print(f"\n{p}: matched by", out[f"{p}_match"].value_counts().to_dict())
    print("  not in data:", out[out[f"{p}_match"] == "not in data"].groupby("country", dropna=False).symbol.size().to_dict())
print("\nPercentiles (firms weighted equally):")
print(out[var_cols].quantile([0.1, 0.5, 0.9]).round(3).T.to_string())

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
