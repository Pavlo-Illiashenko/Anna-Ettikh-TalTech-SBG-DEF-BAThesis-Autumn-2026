"""
================================================================================
STEP 5.1: ANALYSTS AND OWNERSHIP
================================================================================

Firm-level measures of the information environment, taken from the Yahoo
metadata already downloaded in stage 1 (no new download):

  analyst following      number of analysts with a price target or rating
  target dispersion      (highest - lowest price target) / mean price target,
                         only where at least MIN_ANALYSTS analysts
  recommendation         mean analyst recommendation (1 = strong buy ... 5 = sell)
  institutional owners   share of shares held by institutions
  insiders               share of shares held by insiders
  governance risk        ISS governance risk scores (1 = low ... 10 = high):
                         audit, board, compensation, shareholder rights, overall

These are a snapshot on the day the metadata was downloaded (step 1.4, October
2026; the date is in the column snapshot_utc). Yahoo keeps no history of them
outside a few markets, so they describe the firm at that date only: usable in a
cross-section, not in a panel.

Anna's script 13_opacity.py used the first three (analyst following, target
dispersion, institutional ownership) and left out the audit risk score because
it exists almost only for US, Canadian and UK firms; all are kept here, with
their coverage by country, so the choice can be made on the numbers.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx                  (sheet Firms)
          Output/1. Tickers/1.4. Metadata/<symbol>.json        (raw replies)
          Output/1. Tickers/1.5. Choose listing/metadata/<symbol>.json   (raw replies, guessed listings)
Produces: Output/5. Firm-level information/5.1. Analysts and ownership.xlsx
          (sheets: Firms - one row per firm; Coverage by country; Summary)
================================================================================
"""

import json
import os
import pandas as pd

# ============================== CONFIGURATION ==============================

TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
METADATA_DIRS = [r"Output/1. Tickers/1.4. Metadata", r"Output/1. Tickers/1.5. Choose listing/metadata"]
OUTPUT_PATH = r"Output/5. Firm-level information/5.1. Analysts and ownership.xlsx"

MIN_ANALYSTS = 2            # target dispersion only with at least this many analysts

# Yahoo metadata fields kept, and their names here
FIELDS = {
    "numberOfAnalystOpinions": "analysts",
    "recommendationMean": "recommendation_mean",
    "recommendationKey": "recommendation",
    "targetHighPrice": "target_high",
    "targetLowPrice": "target_low",
    "targetMeanPrice": "target_mean",
    "targetMedianPrice": "target_median",
    "currentPrice": "price_at_snapshot",
    "heldPercentInstitutions": "held_by_institutions",
    "heldPercentInsiders": "held_by_insiders",
    "auditRisk": "audit_risk",
    "boardRisk": "board_risk",
    "compensationRisk": "compensation_risk",
    "shareHolderRightsRisk": "shareholder_rights_risk",
    "overallRisk": "overall_risk",
}
COVERAGE = ["analysts", "target_dispersion", "recommendation_mean", "held_by_institutions",
            "held_by_insiders", "audit_risk", "overall_risk"]          # columns in the coverage tables
FIRM_COLUMNS = ["symbol", "yahoo_name", "country", "exchange_name", "price_currency", "weight_pct"]

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


firms = pd.read_excel(TICKERS_PATH, sheet_name="Firms")[FIRM_COLUMNS]
print(f"Firms: {len(firms):,} ({TICKERS_PATH})")


def metadata(symbol):
    for folder in METADATA_DIRS:
        p = os.path.join(folder, file_name(symbol) + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            return d.get("info", d), d.get("downloaded_utc")
    return {}, None


rows = []
for s in firms.symbol:
    info, when = metadata(s)
    row = {"symbol": s, "snapshot_utc": when, "has_metadata": bool(info)}
    row.update({new: info.get(old) for old, new in FIELDS.items()})
    rows.append(row)
out = firms.merge(pd.DataFrame(rows), on="symbol")
num = [c for c in FIELDS.values() if c != "recommendation"]
out[num] = out[num].apply(pd.to_numeric, errors="coerce")
out.loc[out.analysts == 0, "analysts"] = None          # Yahoo sometimes gives 0 for "no coverage"
ok = (out.analysts >= MIN_ANALYSTS) & (out.target_mean > 0) & out.target_high.notna() & out.target_low.notna()
out["target_dispersion"] = ((out.target_high - out.target_low) / out.target_mean).where(ok)
print(f"Firms with metadata: {int(out.has_metadata.sum()):,}; snapshot dates: "
      f"{out.snapshot_utc.astype(str).str[:10].value_counts().head(3).to_dict()}")

# ---- coverage ----
summary = pd.DataFrame([{"measure": c, "firms": int(out[c].notna().sum()),
                         "share_of_firms": round(out[c].notna().mean(), 3),
                         "weight_pct": round(out.weight_pct[out[c].notna()].sum(), 2),
                         "median": out[c].median()} for c in COVERAGE])
summary.loc[len(summary)] = ["all firms", len(out), 1.0, round(out.weight_pct.sum(), 2), None]
by_country = (out.groupby("country")
              .agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"),
                   **{f"{c}_share": (c, lambda x: x.notna().mean()) for c in COVERAGE},
                   **{f"{c}_median": (c, "median") for c in ["analysts", "target_dispersion", "held_by_institutions"]})
              .sort_values("firms", ascending=False).round(3).reset_index())
print("\n" + summary.to_string(index=False))
print("\nLargest countries:\n" + by_country.head(15)[["country", "firms"] + [f"{c}_share" for c in COVERAGE[:4]]
                                                     + ["held_by_institutions_median"]].to_string(index=False))

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    by_country.to_excel(xl, sheet_name="Coverage by country", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
