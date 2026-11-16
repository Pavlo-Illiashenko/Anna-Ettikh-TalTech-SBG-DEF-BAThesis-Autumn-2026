"""
================================================================================
STEP 8.9: MACRO
================================================================================

Adds the country-level macro variables to every firm of the TTM sample, from
the World Bank series of step 6.1 (World Development Indicators):
  GDP per capita   NY.GDP.PCAP.CD, current US dollars
  GDP growth       NY.GDP.MKTP.KD.ZG, real, % per year
  Inflation        FP.CPI.TOTL.ZG, consumer prices, % per year

The twelve months of the TTM sample run to mid-2026, so the last complete year
is LAST_YEAR (2025). For each series:
  last       the value of LAST_YEAR, or the latest year back to EARLIEST_LAST
             (2023) where LAST_YEAR is missing (UAE, Bermuda, Cayman Islands,
             Monaco: 2024); the year is kept. Anna took the latest year back to
             2018 (her script 07_country_vars.py); this keeps it closer.
  avg5       mean over 2021-2025, at least 4 of the 5 years
  avg10      mean over 2016-2025, at least 8 of the 10 years
  vol10      standard deviation over 2016-2025, at least 8 of the 10 years
  vol20      standard deviation over 2006-2025, at least 16 of the 20 years
GDP per capita enters in logs: ln of the last value and ln of the averages
(the average of the level, then the log). Its volatility is the standard
deviation of the yearly change of ln GDP per capita in current US dollars
(ln GDP per capita in year t minus year t-1): the swings of economic
conditions measured in dollars, real growth and the exchange rate together.
GDP growth and inflation: volatility is the standard deviation of the yearly
values. The volatility windows include 2020 (COVID), which raises growth
volatility everywhere.

Matching. Firms are matched by the ISO3 code of 7.1; where the World Bank has no
row under that code, by the World Bank name kept in 7.1 (Jersey and Guernsey:
"Channel Islands", CHI). Taiwan is not in the World Bank data: its firms (535)
get NA, as do Isle of Man and Liechtenstein.

Reads:    Output/8. TTM sample/8.8. Other firm-level variables.xlsx   (sheet Firms: symbol, iso3, country)
          Output/6. Country-level data/6.1. Macro.xlsx              (sheet Data)
Produces: Output/8. TTM sample/8.9. Macro.xlsx
          (sheets: Firms - one row per firm with its country's macro
           variables; Countries - one row per country of the sample; Summary)
================================================================================
"""

import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

FIRMS_PATH = r"Output/8. TTM sample/8.8. Other firm-level variables.xlsx"
MACRO_PATH = r"Output/6. Country-level data/6.1. Macro.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.9. Macro.xlsx"

LAST_YEAR = 2025            # last complete year before the end of the twelve months
EARLIEST_LAST = 2023        # "last" value: LAST_YEAR, or the latest year back to this one
WINDOWS = {"avg5": (2021, 2025), "avg10": (2016, 2025), "vol10": (2016, 2025), "vol20": (2006, 2025)}
MIN_SHARE = 0.8             # a window needs values for at least this share of its years

SERIES = {"gdppc": "NY.GDP.PCAP.CD", "growth": "NY.GDP.MKTP.KD.ZG", "inflation": "FP.CPI.TOTL.ZG"}

# ===========================================================================

firms = pd.read_excel(FIRMS_PATH, sheet_name="Firms")[["symbol", "yahoo_name", "iso3", "country", "weight_pct"]]
data = pd.read_excel(MACRO_PATH, sheet_name="Data")
data = data[~data.is_aggregate].sort_values(["iso3", "year"])
print(f"Firms: {len(firms):,} ({FIRMS_PATH}); macro: {data.iso3.nunique()} countries, "
      f"{data.year.min()}-{data.year.max()} ({MACRO_PATH})")
missing = [c for c in SERIES.values() if c not in data.columns]
if missing:
    raise ValueError(f"Series not in {MACRO_PATH}: {missing}")

# yearly change of ln GDP per capita (current US dollars), for its volatility
data["dln_gdppc"] = data.groupby("iso3")[SERIES["gdppc"]].transform(lambda s: np.log(s).diff())


def window(s, years, how):
    """Mean or standard deviation of a yearly series over years, if enough years have values."""
    y0, y1 = years
    v = s[(s.index >= y0) & (s.index <= y1)].dropna()
    if len(v) < MIN_SHARE * (y1 - y0 + 1):
        return None
    return v.mean() if how == "mean" else v.std()


rows = []
for iso3, g in data.groupby("iso3"):
    g = g.set_index("year")
    row = {"iso3": iso3, "world_bank_name": g.country.iloc[0]}
    for name, code in SERIES.items():
        s = g[code]
        recent = s[(s.index >= EARLIEST_LAST) & (s.index <= LAST_YEAR)].dropna()
        row[f"{name}_last"] = recent.iloc[-1] if len(recent) else None
        row[f"{name}_last_year"] = int(recent.index[-1]) if len(recent) else None
        row[f"{name}_avg5"] = window(s, WINDOWS["avg5"], "mean")
        row[f"{name}_avg10"] = window(s, WINDOWS["avg10"], "mean")
        vol_source = g["dln_gdppc"] if name == "gdppc" else s
        row[f"{name}_vol10"] = window(vol_source, WINDOWS["vol10"], "std")
        row[f"{name}_vol20"] = window(vol_source, WINDOWS["vol20"], "std")
    for k in ["last", "avg5", "avg10"]:
        row[f"ln_gdppc_{k}"] = np.log(row[f"gdppc_{k}"]) if row[f"gdppc_{k}"] else None
    rows.append(row)
macro = pd.DataFrame(rows)

# ---- match firms: by ISO3, else by World Bank name ----
by_iso3 = macro.set_index("iso3")
by_name = macro.set_index("world_bank_name")
cols = [c for c in macro.columns if c not in ("iso3", "world_bank_name")]
matched = []
for f in firms.itertuples():
    if f.iso3 in by_iso3.index:
        r, how = by_iso3.loc[f.iso3], "ISO3"
    elif f.country in by_name.index:
        r, how = by_name.loc[f.country], "World Bank name"
    else:
        r, how = None, "not in World Bank data"
    matched.append({"symbol": f.symbol, "macro_match": how,
                    "macro_iso3": None if r is None else (f.iso3 if how == "ISO3" else by_name.loc[f.country].name),
                    **({c: (None if r is None else r[c]) for c in cols})})
out = firms.merge(pd.DataFrame(matched), on="symbol")
if (out.macro_match == "World Bank name").any():
    out.loc[out.macro_match == "World Bank name", "macro_iso3"] = out.country.map(
        dict(zip(macro.world_bank_name, macro.iso3)))

order = ["ln_gdppc", "gdppc", "growth", "inflation"]
var_cols = [f"{n}_{k}" for n in order for k in ["last", "last_year", "avg5", "avg10", "vol10", "vol20"]
            if f"{n}_{k}" in out.columns]
out = out[["symbol", "yahoo_name", "iso3", "country", "macro_match", "macro_iso3"] + var_cols + ["weight_pct"]]

countries = (out.groupby(["iso3", "country", "macro_match"], dropna=False)
             .agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum")).reset_index()
             .merge(macro.rename(columns={"iso3": "macro_iso3"}), how="left",
                    left_on="country", right_on="world_bank_name")
             .sort_values("weight_pct", ascending=False))

w = out.weight_pct
items = [("firms in the TTM sample", out.symbol.notna())]
items += [(f"with {c}", out[c].notna()) for c in var_cols if not c.endswith("last_year")]
items += [(f"{n} last value from {y}", out[f"{n}_last_year"] == y) for n in SERIES for y in [2023, 2024]]
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in items], columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))
print("\nNot matched:", out[out.macro_match == "not in World Bank data"].groupby("country", dropna=False)
      .symbol.size().to_dict())
print("\nCountry-level percentiles (firms weighted equally):")
print(out[[c for c in var_cols if not c.endswith("last_year")]].quantile([0.1, 0.5, 0.9]).round(3).T.to_string())

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
