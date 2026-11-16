"""
================================================================================
STEP 7.1: COUNTRY
================================================================================

Gives every firm in the ticker list one country, with its ISO2 and ISO3 codes,
for merging with the country-level data (steps 6.1-6.3) and as a check on the
currencies.

Which country. A firm has three candidate countries: its headquarters (Yahoo's
company profile), its country of registration (the first two letters of its
ISIN) and the country of its stock exchange. The country-level variables
(corruption, disclosure, GDP) describe the environment the firm operates and is
governed in, so the country is the headquarters, as Anna had it. In order:
  1. Overrides   a country set by hand for a firm (Input, sheet Overrides)
  2. Yahoo       1.6, column country (Yahoo's headquarters country)
  3. ISIN        the ISIN country, where Yahoo has none, unless it is an
                 offshore place of registration (Cayman Islands, Bermuda and
                 others: Input, sheet Offshore); then the firm has no country
The ISIN country is kept next to it. Where it differs from the headquarters and
is not offshore, the firm is listed in sheet Check: most are firms that moved
their legal seat (Linde: UK headquarters, Irish ISIN), but Yahoo is sometimes
the one that is off (PDD: Yahoo says Ireland, the business is in China). A
correction goes into the Overrides sheet.

Codes. Yahoo gives country names. They are matched to the World Bank country
list (saved by step 6.1) by name; the names spelled differently there (South
Korea, Taiwan, Turkey...) are in Input, sheet Names, with their codes and the
World Bank's own name. The World Bank's name matters because some countries
appear in its data without an ISO3 code (Taiwan, Jersey in the governance
indicators).

Coverage. For each country, whether steps 6.1-6.3 have any value for it, found
by ISO3 code or, failing that, by the World Bank name: macro (6.1), governance
indicators (6.2), Doing Business, national row (6.3).

Reads:    Output/1. Tickers/1.6. Tickers.xlsx                     (sheet Firms)
          Input/7. Country and FX/Country rules.xlsx               (sheets Names, Offshore, Overrides)
          Output/6. Country-level data/6.1. Macro/countries.json   (World Bank country list)
          Output/6. Country-level data/6.1. Macro.xlsx             (sheet Data)
          Output/6. Country-level data/6.2. Governance indicators.xlsx   (sheet Data)
          Output/6. Country-level data/6.3. Doing Business.xlsx    (sheet Data)
Produces: Output/7. Country and FX/7.1. Country.xlsx
          (sheets: Firms - one row per firm with its country and where it came
           from; Countries - firms, weight and data coverage per country;
           Check - headquarters differs from the ISIN country; Summary)
================================================================================
"""

import json
import pandas as pd

# ============================== CONFIGURATION ==============================

TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
RULES_PATH = r"Input/7. Country and FX/Country rules.xlsx"
WB_COUNTRIES_PATH = r"Output/6. Country-level data/6.1. Macro/countries.json"
MACRO_PATH = r"Output/6. Country-level data/6.1. Macro.xlsx"
WGI_PATH = r"Output/6. Country-level data/6.2. Governance indicators.xlsx"
DOING_BUSINESS_PATH = r"Output/6. Country-level data/6.3. Doing Business.xlsx"
OUTPUT_PATH = r"Output/7. Country and FX/7.1. Country.xlsx"

# ===========================================================================

firms = pd.read_excel(TICKERS_PATH, sheet_name="Firms")
print(f"Firms: {len(firms):,} ({TICKERS_PATH})")
names = pd.read_excel(RULES_PATH, sheet_name="Names")
offshore = set(pd.read_excel(RULES_PATH, sheet_name="Offshore").isin_country)
overrides = pd.read_excel(RULES_PATH, sheet_name="Overrides", dtype=str)
print(f"Rules: {len(names)} names, {len(offshore)} offshore ISIN countries, {len(overrides)} overrides ({RULES_PATH})")

with open(WB_COUNTRIES_PATH, encoding="utf-8") as fh:
    wb = pd.DataFrame([{"iso2": c["iso2Code"], "iso3": c["id"], "world_bank_name": c["name"],
                        "region": c["region"]["value"], "income_group": c["incomeLevel"]["value"]}
                       for c in json.load(fh)["records"] if c["region"]["value"] != "Aggregates"])

# One table of every country a firm can get: the World Bank list plus the Names sheet
by_name = dict(zip(wb.world_bank_name, wb.iso2)) | dict(zip(names.yahoo_name, names.iso2))
codes = pd.concat([wb, names[~names.iso2.isin(wb.iso2)][["iso2", "iso3", "world_bank_name"]]], ignore_index=True)
codes = codes.set_index("iso2")
for r in names.itertuples():        # the Names sheet decides the World Bank name used for merging
    codes.loc[r.iso2, "world_bank_name"] = r.world_bank_name

unknown = sorted(set(firms.country.dropna()) - set(by_name))
if unknown:
    raise ValueError(f"Yahoo country names neither in the World Bank list nor in sheet Names: {unknown}")
bad_overrides = sorted(set(overrides.iso2) - set(codes.index))
if bad_overrides:
    raise ValueError(f"Overrides with an unknown iso2 code: {bad_overrides}")

# ---- country per firm ----
out = firms[["symbol", "yahoo_name", "country", "isins", "exchange_name", "price_currency",
             "financials_currency", "weight_pct"]].rename(columns={"country": "yahoo_country"})
out["yahoo_iso2"] = out.yahoo_country.map(by_name)
out["isin_iso2"] = out.isins.str[:2]          # several ISINs (4 firms): all from the same country
out["isin_offshore"] = out.isin_iso2.isin(offshore)

out["iso2"] = out.symbol.map(dict(zip(overrides.symbol, overrides.iso2))).astype(object)
out["source"] = None
out.loc[out.iso2.notna(), "source"] = "override"
take = out.iso2.isna() & out.yahoo_iso2.notna()
out.loc[take, "iso2"] = out.yahoo_iso2[take]
out.loc[take, "source"] = "Yahoo"
take = out.iso2.isna() & out.isin_iso2.notna() & ~out.isin_offshore & out.isin_iso2.isin(codes.index)
out.loc[take, "iso2"] = out.isin_iso2[take]
out.loc[take, "source"] = "ISIN"
out["source"] = out.source.fillna("none")
out["iso3"] = out.iso2.map(codes.iso3)
out["country"] = out.iso2.map(codes.world_bank_name)
out["region"] = out.iso2.map(codes.region)
out["income_group"] = out.iso2.map(codes.income_group)
out["hq_differs_from_isin"] = out.yahoo_iso2.notna() & out.isin_iso2.notna() & (out.yahoo_iso2 != out.isin_iso2)
out = out[["symbol", "yahoo_name", "iso2", "iso3", "country", "source", "yahoo_country", "isin_iso2",
           "isin_offshore", "hq_differs_from_isin", "region", "income_group", "exchange_name",
           "price_currency", "financials_currency", "weight_pct"]]


# ---- coverage in the country-level data ----
def has_values(path, national_only=False):
    """ISO3 codes and names of the places with at least one value in a step-6 Data sheet."""
    d = pd.read_excel(path, sheet_name="Data")
    if national_only:
        d = d[d.national]
    name_col = "unit" if "unit" in d.columns else "country"
    series = [c for c in d.columns if c not in ("iso3", "country", "unit", "year", "national", "is_aggregate")]
    d = d[d[series].notna().any(axis=1)]
    return set(d.iso3.dropna()), set(d[name_col].dropna())


countries = (out[out.iso2.notna()].groupby(["iso2", "iso3", "country"], dropna=False)
             .agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum")).reset_index()
             .sort_values("weight_pct", ascending=False))
for col, path, national_only in [("in_macro", MACRO_PATH, False), ("in_governance", WGI_PATH, False),
                                 ("in_doing_business", DOING_BUSINESS_PATH, True)]:
    iso3s, wb_names = has_values(path, national_only)
    countries[col] = countries.iso3.isin(iso3s) | countries.country.isin(wb_names)
    print(f"  coverage read: {path}")

# ---- check list: headquarters differs from a non-offshore ISIN country ----
check = out[out.hq_differs_from_isin & ~out.isin_offshore].sort_values("weight_pct", ascending=False)

w = out.weight_pct
rows = [("firms", out.symbol.notna()),
        ("country from override", out.source == "override"),
        ("country from Yahoo (headquarters)", out.source == "Yahoo"),
        ("country from ISIN (Yahoo has none)", out.source == "ISIN"),
        ("no country", out.source == "none"),
        ("country = ISIN country", out.isin_iso2.notna()
         & out.isin_iso2.eq(out.iso2)),
        ("headquarters differs, ISIN offshore", out.hq_differs_from_isin & out.isin_offshore),
        ("headquarters differs, ISIN not offshore (sheet Check)", out.hq_differs_from_isin & ~out.isin_offshore)]
for c in ["in_macro", "in_governance", "in_doing_business"]:
    rows.append((f"in a country without {c[3:].replace('_', ' ')} data", out.iso2.isin(countries.iso2[~countries[c]])))
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in rows],
                       columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))
print(f"\nCountries: {len(countries)}. Missing from some country-level data:")
print(countries[~countries[["in_macro", "in_governance", "in_doing_business"]].all(axis=1)].to_string(index=False))
print(f"\nCheck (headquarters differs from a non-offshore ISIN country), largest 15 of {len(check)}:")
print(check[["symbol", "yahoo_name", "yahoo_country", "isin_iso2", "weight_pct"]].head(15).to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    countries.to_excel(xl, sheet_name="Countries", index=False)
    check.to_excel(xl, sheet_name="Check", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
