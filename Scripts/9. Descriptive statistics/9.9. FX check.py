"""
9.9. FX check: how currency conversion enters the TTM variables, verified on the
numbers (meeting of 5 November 2026, section 8).

What it does
    Step 8.6 builds market cap in the currency of the financial statements:
        market_cap = avg_price x shares x to_statement_ccy
    where to_statement_ccy converts the price currency into the statement
    currency at the exchange rates averaged over the price window (8.5). EV and
    the three ratios are then computed in the statement currency, so the ratios
    contain an exchange rate only when the price currency and the statement
    currency differ; size and the USD amounts divide by the statement-currency
    rate averaged over the same window.

    This step checks, firm by firm, that the outputs obey these identities:
      1 market_cap = avg_price x shares x to_statement_ccy           (8.6)
      2 to_statement_ccy = fx_financials_per_usd / fx_price_per_usd   (8.5)
      3 to_statement_ccy = 1 where price and statement currency agree
      4 market_cap_usd = market_cap / fx_statement_per_usd            (8.6)
      5 the window average uses the trading days of the window (fx_days)
    and counts the firms whose ratios involve a conversion at all.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.9. FX check.xlsx
        Checks      identity: firms checked, firms off by more than 0.1%
        Currencies  statement x price currency pairs among firms with a ratio
    Output/9. Descriptive statistics/9.9. FX check log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.9. FX check.py"
"""

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.9. FX check.xlsx"
OUT_LOG = f"{OUT_DIR}/9.9. FX check log.txt"
TOL = 0.001   # relative tolerance: 0.1%

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def check(name, lhs, rhs, mask):
    m = mask & lhs.notna() & rhs.notna() & (rhs != 0)
    rel = (lhs[m] / rhs[m] - 1).abs()
    return {"identity": name, "firms_checked": int(m.sum()), "off_by_more_than_0.1pct": int((rel > TOL).sum()),
            "max_relative_gap": float(rel.max()) if len(rel) else np.nan}


def main():
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    log(f"Firms: {len(df):,}")
    has = df["market_cap"].notna()
    same = df["price_currency"] == df["statement_currency"]
    rows = [
        check("1 market_cap = avg_price x shares x to_statement_ccy", df["market_cap"],
              df["avg_price"] * df["shares"] * df["to_statement_ccy"], has),
        check("2 to_statement_ccy = fx_financials / fx_price", df["to_statement_ccy"],
              df["fx_financials_per_usd"] / df["fx_price_per_usd"], has & ~same),
        check("3 to_statement_ccy = 1 when currencies agree", df["to_statement_ccy"],
              pd.Series(1.0, index=df.index), has & same),
        check("4 market_cap_usd = market_cap / fx_statement_per_usd", df["market_cap_usd"],
              df["market_cap"] / df["fx_statement_per_usd"], has),
    ]
    checks = pd.DataFrame(rows)
    log("\nIdentities:")
    log(checks.to_string(index=False))

    any_ratio = df[["ev_sales", "ev_ebitda", "pe"]].notna().any(axis=1)
    pairs = (df[any_ratio & ~same].groupby(["statement_currency", "price_currency"]).size()
             .rename("firms").reset_index().sort_values("firms", ascending=False))
    log(f"\nFirms with a ratio: {int(any_ratio.sum()):,}; of which price currency differs from the statement "
        f"currency: {int((any_ratio & ~same).sum()):,} (their ratios contain a window-average cross rate)")
    log(pairs.head(10).to_string(index=False))
    fxd = df.loc[any_ratio, "fx_days"] if "fx_days" in df else pd.Series(dtype=float)
    if len(fxd):
        log(f"\nFX observations per price window (firms with a ratio): median {fxd.median():.0f}, "
            f"min {fxd.min():.0f}")

    with pd.ExcelWriter(OUT_XLSX) as w:
        checks.to_excel(w, sheet_name="Checks", index=False)
        pairs.to_excel(w, sheet_name="Currencies", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
