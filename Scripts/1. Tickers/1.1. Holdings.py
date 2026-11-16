"""
================================================================================
STEP 1.1: HOLDINGS
================================================================================

Reads the Vanguard Total World Stock ETF (VT) holdings file and produces the list
of holdings the pipeline works with: one row per ISIN.

The file is Vanguard's own data feed behind the holdings table on its website,
copied by hand from the browser on 22 September 2026 (holdings as of 31 August
2026). Vanguard offers no download, so the file cannot be recaptured later.

Kept: equity holdings that are common stock and carry a valid ISIN.
Dropped, each with a reason in the second sheet:
  - preferred shares, rights and warrants: separate securities of a company
    already in the list, with no financial statements of their own;
  - holdings without a valid ISIN: stage 1 finds tickers by ISIN;
  - holdings Vanguard values at zero: written-off positions such as blocked
    Russian depositary receipts and earnout rights, not companies to value;
  - a second line with an ISIN already in the list (split lots, the same share
    under two tickers): the first line is kept.

The Vanguard ticker is kept for later steps (1.3 uses it to guess tickers when
the ISIN search finds nothing), but a holding without one is not dropped.

Vanguard's price per share (market value / shares held, US dollars, 31 August
2026) is kept as a reference for checking which listing Vanguard holds.

Reads:    Input/1. Tickers/vt_holdings.json
Produces: Output/1. Tickers/1.1. Holdings.xlsx
          (sheets: Holdings, Dropped, Source)
================================================================================
"""

import json
import re
import pandas as pd

# ============================== CONFIGURATION ==============================

HOLDINGS_PATH = r"Input/1. Tickers/vt_holdings.json"
OUTPUT_PATH = r"Output/1. Tickers/1.1. Holdings.xlsx"

NOT_COMMON_STOCK = {"EQ.PREF": "preferred share",   # Vanguard security types dropped
                    "EQ.RIGHT": "right",
                    "EQ.WRT": "warrant"}
ISIN_PATTERN = r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$"           # 2-letter country, 9 characters, check digit

# ===========================================================================


def number(text):
    """'$4,414,495,879' or '19,994,999' or '4.29%' -> float; empty -> None."""
    if text is None:
        return None
    cleaned = re.sub(r"[^0-9.\-]", "", str(text))
    return float(cleaned) if cleaned not in ("", "-", ".") else None


print("Reading:", HOLDINGS_PATH)
with open(HOLDINGS_PATH, encoding="utf-8") as fh:
    payload = json.load(fh)
details = payload["holdingDetails"]
as_of = details["asOfDate"]
raw = details["equityHoldings"]
print(f"  as of {as_of}: {len(raw):,} equity holdings")

rows = []
for h in raw:
    isin = str(h.get("isin") or "").strip().upper()
    ticker = str(h.get("ticker") or "").strip().upper()
    shares = number(h.get("shareQuantity"))
    value = number(h.get("marketValueBaseCurrency"))
    rows.append({
        "isin": isin,
        "isin_country": isin[:2] if re.match(ISIN_PATTERN, isin) else None,
        "vanguard_ticker": ticker or None,
        "name": h.get("securityLongDescription"),
        "short_name": h.get("securityShortDescription"),
        "security_type": h.get("securityType"),
        "sedol": h.get("sedol"),
        "cusip": h.get("cusip"),
        "shares_held": shares,
        "market_value_usd": value,
        "weight_pct": number(h.get("marketValuePercentage")),
        "vanguard_price_usd": value / shares if value and shares else None,
    })
df = pd.DataFrame(rows)

# ---- drop rules, applied in order; each holding gets the first reason it fails ----
df["drop_reason"] = None
not_common = df.security_type.isin(NOT_COMMON_STOCK)
df.loc[not_common, "drop_reason"] = "not common stock: " + df.loc[not_common, "security_type"].map(NOT_COMMON_STOCK)
no_isin = df.drop_reason.isna() & df.isin_country.isna()
df.loc[no_isin, "drop_reason"] = "no valid ISIN"
zero_value = df.drop_reason.isna() & ~(df.market_value_usd.fillna(0) > 0)
df.loc[zero_value, "drop_reason"] = "zero market value"
dup =df.drop_reason.isna() & df.duplicated(subset="isin", keep="first") & df.isin_country.notna()
df.loc[dup, "drop_reason"] = "duplicate ISIN (first line kept)"

kept = df[df.drop_reason.isna()].drop(columns="drop_reason").reset_index(drop=True)
dropped = df[df.drop_reason.notna()].reset_index(drop=True)

print("\nDropped:")
print(dropped.drop_reason.value_counts().to_string() if len(dropped) else "  none")
print(f"\nKept: {len(kept):,} holdings, {kept.isin_country.nunique()} ISIN countries")
print(f"  without a Vanguard ticker: {int(kept.vanguard_ticker.isna().sum())}")
print("  largest ISIN countries:", kept.isin_country.value_counts().head(8).to_dict())

source = pd.DataFrame({"item": ["file", "as of", "equity holdings in file", "kept", "dropped"],
                       "value": [HOLDINGS_PATH, as_of, len(raw), len(kept), len(dropped)]})

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    kept.to_excel(xl, sheet_name="Holdings", index=False)
    dropped.to_excel(xl, sheet_name="Dropped", index=False)
    source.to_excel(xl, sheet_name="Source", index=False)
print("\nWrote:", OUTPUT_PATH)
