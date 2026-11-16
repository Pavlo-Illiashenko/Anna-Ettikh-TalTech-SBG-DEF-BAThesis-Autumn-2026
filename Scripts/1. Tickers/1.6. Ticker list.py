"""
================================================================================
STEP 1.6: TICKER LIST
================================================================================

The result of stage 1: one row per firm, with its Yahoo ticker. This is the
only file stage 2 reads.

Holdings become firms. Several Vanguard lines can lead to the same Yahoo ticker:
the same company under different ISINs (registered and loyalty-share lines of
French companies, for example). They are one firm, so they are merged into one
row; the ISINs, names and Vanguard values of all lines are kept.

Firm details come from the metadata of the chosen listing (1.4, or 1.5 for
guessed listings): country of the headquarters, sector, industry, price currency
and financials currency. The flags of step 1.5 are carried over (1 = yes,
0 = no); nothing is dropped here, so the decisions stay visible and are taken later.

Not merged here: one company with two different tickers, such as a Chinese
company with an A share in Shanghai and an H share in Hong Kong. Those are
different securities (different ISINs, prices and tickers), so they stay two
rows. They are listed in the sheet Possible duplicates - firms whose Yahoo
names are the same once punctuation and case are ignored - and are settled once
the financial statements are downloaded (identical statements = one company).

Reads:    Output/1. Tickers/1.5. Choose listing.xlsx    (sheet Holdings)
          Output/1. Tickers/1.4. Metadata/                (raw replies)
          Output/1. Tickers/1.5. Choose listing/metadata/ (raw replies, guessed listings)
Produces: Output/1. Tickers/1.6. Tickers.xlsx
          (sheets: Firms - one row per firm; Holdings - one row per holding with
           its firm or the reason it has none; Several lines - firms built from
           more than one holding; Possible duplicates - firms with the same
           Yahoo name; Summary)
================================================================================
"""

import json
import os
import re
import pandas as pd

# ============================== CONFIGURATION ==============================

CHOSEN_PATH = r"Output/1. Tickers/1.5. Choose listing.xlsx"
METADATA_DIRS = [r"Output/1. Tickers/1.4. Metadata", r"Output/1. Tickers/1.5. Choose listing/metadata"]
OUTPUT_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"

FLAGS = ["flag_secondary_venue", "flag_no_trading", "flag_last_trade_old", "flag_price_far_from_vanguard"]
DETAILS = ["longName", "country", "sector", "industry", "currency", "financialCurrency",
           "exchange", "fullExchangeName", "marketCap", "sharesOutstanding"]

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


hold = pd.read_excel(CHOSEN_PATH, sheet_name="Holdings")
print(f"Holdings: {len(hold):,} ({CHOSEN_PATH})")


def metadata(symbol):
    for folder in METADATA_DIRS:
        p = os.path.join(folder, file_name(symbol) + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            return d.get("info", d)
    return {}


with_ticker = hold[hold.symbol.notna()].copy()
for f in FLAGS:
    with_ticker[f] = with_ticker[f].fillna(False).astype(bool)

firms = (with_ticker.groupby("symbol", sort=False)
         .agg(isins=("isin", lambda s: " | ".join(s)),
              vanguard_names=("vanguard_name", lambda s: " | ".join(dict.fromkeys(s))),
              holdings_merged=("isin", "size"),
              market_value_usd=("market_value_usd", "sum"),
              weight_pct=("weight_pct", "sum"),
              how_chosen=("how", "first"),
              traded_value_usd=("traded_value_usd", "first"),
              price_ratio_to_vanguard=("price_ratio_to_vanguard", "first"),
              **{f: (f, "max") for f in FLAGS})
         .reset_index())
details = pd.DataFrame([{"symbol": s, **{k: metadata(s).get(k) for k in DETAILS}} for s in firms.symbol])
firms = details.merge(firms, on="symbol")
firms = firms.rename(columns={"longName": "yahoo_name", "currency": "price_currency",
                              "financialCurrency": "financials_currency", "fullExchangeName": "exchange_name"})
firms["any_flag"] = firms[FLAGS].any(axis=1)
for f in FLAGS + ["any_flag"]:
    firms[f] = firms[f].astype(int)          # 1 = yes, 0 = no
firms = firms.sort_values("market_value_usd", ascending=False).reset_index(drop=True)

hold_out = hold.merge(firms[["symbol"]].assign(firm_symbol=firms.symbol), on="symbol", how="left")
hold_out["result"] = hold_out.firm_symbol.notna().map({True: "in firm list", False: "no ticker"})
several = firms[firms.holdings_merged > 1]

name_key = firms.yahoo_name.fillna("").map(lambda n: re.sub(r"[^0-9a-z]+", "", n.lower()))
dup = firms[(name_key != "") & name_key.duplicated(keep=False)].assign(name_key=name_key)
dup = dup.sort_values(["name_key", "market_value_usd"], ascending=[True, False])[
    ["name_key", "symbol", "yahoo_name", "isins", "vanguard_names", "exchange_name", "price_currency",
     "market_value_usd", "how_chosen"]]

summary = pd.DataFrame({
    "item": ["holdings", "holdings with a ticker", "holdings without a ticker", "firms",
             "firms built from several holdings", "firms sharing a Yahoo name with another firm",
             "firms with any flag"] + [f"firms flagged: {f[5:].replace('_', ' ')}" for f in FLAGS],
    "count": [len(hold), len(with_ticker), len(hold) - len(with_ticker), len(firms), len(several), len(dup),
              int(firms.any_flag.sum())] + [int(firms[f].sum()) for f in FLAGS]})
print("\n" + summary.to_string(index=False))
print("\nFirms by headquarters country (largest):")
print(firms.country.value_counts().head(12).to_string())
print("\nHoldings without a ticker, by reason:")
print(hold[hold.symbol.isna()].how.value_counts().to_string())

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    firms.to_excel(xl, sheet_name="Firms", index=False)
    hold_out.to_excel(xl, sheet_name="Holdings", index=False)
    several.to_excel(xl, sheet_name="Several lines", index=False)
    dup.to_excel(xl, sheet_name="Possible duplicates", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
