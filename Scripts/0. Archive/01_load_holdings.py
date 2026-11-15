"""Step 1 - load the VT holdings file and normalise it.

Accepts the JSON payload captured from Vanguard's fund-data endpoint
(holdingDetails.equityHoldings) or a CSV/XLSX export. Writes
output/holdings_clean.csv and prints the universe stats for the memo.
"""
import json
import sys
import pandas as pd
import config
from markets import iso_of, region_of

CSV_WANT = {
    "ticker":  ["ticker", "symbol"],
    "name":    ["holdings", "name", "security", "description"],
    "isin":    ["isin"],
    "sedol":   ["sedol"],
    "cusip":   ["cusip"],
    "value":   ["market value", "marketvalue"],
    "weight":  ["% of fund", "weight", "percent"],
    "shares":  ["shares", "quantity"],
}


def _money(s):
    return pd.to_numeric(
        s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")


def _from_json(path):
    d = json.loads(path.read_text())
    hd = d.get("holdingDetails")
    if not hd or "equityHoldings" not in hd:
        sys.exit(f"{path.name}: no holdingDetails.equityHoldings found. "
                 f"Top-level keys: {list(d)}")
    eq = pd.DataFrame(hd["equityHoldings"])
    out = pd.DataFrame({
        "ticker": eq.get("ticker"),
        "name":   eq.get("securityLongDescription"),
        "isin":   eq.get("isin"),
        "sedol":  eq.get("sedol"),
        "cusip":  eq.get("cusip"),
        "shares": _money(eq.get("shareQuantity")),
        "value":  _money(eq.get("marketValueBaseCurrency")),
        "weight": _money(eq.get("marketValuePercentage")),
        "security_type": eq.get("securityType"),
    })
    return out, hd.get("asOfDate", "unknown")


def _from_table(path):
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, dtype=str)
    else:
        df = pd.read_csv(path, dtype=str, on_bad_lines="skip",
                         encoding_errors="replace")
    df.columns = [str(c).strip() for c in df.columns]
    low = {c: c.lower() for c in df.columns}
    out = pd.DataFrame()
    for want, keys in CSV_WANT.items():
        col = next((c for c in df.columns if any(k in low[c] for k in keys)), None)
        out[want] = df[col] if col else pd.NA
    for n in ("value", "weight", "shares"):
        out[n] = _money(out[n])
    out["security_type"] = "EQ.STOCK"
    return out, "unknown"


def load(path=None):
    path = path or config.HOLDINGS_FILE
    if not path.exists():
        alt = path.with_suffix(".json")
        if alt.exists():
            path = alt
        else:
            sys.exit(f"Holdings file not found: {path}")

    out, as_of = (_from_json(path) if path.suffix.lower() == ".json"
                  else _from_table(path))

    out["ticker"] = out.ticker.astype(str).str.strip().str.upper()
    out["isin"] = out["isin"].astype(str).str.strip().str.upper()
    out["iso"] = out["isin"].map(iso_of)
    out["region_isin"] = out["isin"].map(region_of)

    bad = {"", "NAN", "NONE", "--", "-"}
    out["has_ticker"] = ~out.ticker.isin(bad)
    out["has_isin"] = out.iso.str.len().eq(2)
    # Common equity only. Preferred lines, rights and warrants are different
    # securities on the same firm: they carry no revenue or EBITDA of their own,
    # and a preferred line resolves to the ordinary share's symbol, which would
    # enter the same firm twice (LIBERTY LATIN AMERICAN pref -> LILAK).
    NOT_COMMON = {"EQ.PREF", "EQ.RIGHT", "EQ.WRT"}
    out["is_common"] = ~out.security_type.isin(NOT_COMMON)
    out["usable"] = out.has_ticker & out.has_isin & out.is_common

    out.attrs["as_of"] = as_of
    out.to_csv(config.OUTPUT_DIR / "holdings_clean.csv", index=False)
    (config.OUTPUT_DIR / "holdings_asof.txt").write_text(
        f"source_file={path.name}\nas_of={as_of}\nrows={len(out)}\n")
    return out


def report(df):
    print(f"Source file  : {config.HOLDINGS_FILE.name}")
    print(f"As of        : {df.attrs.get('as_of')}")
    print(f"Equity rows  : {len(df):,}")
    print(f"With ticker  : {int(df.has_ticker.sum()):,} ({df.has_ticker.mean():.1%})")
    print(f"With ISIN    : {int(df.has_isin.sum()):,} ({df.has_isin.mean():.1%})")
    print(f"Usable (both): {int(df.usable.sum()):,} ({df.usable.mean():.1%})")
    print(f"ISIN countries: {df.loc[df.usable, 'iso'].nunique()}")
    print("\nHoldings by region (from ISIN):")
    print(df[df.usable].region_isin.value_counts().to_string())
    print("\nTop 15 ISIN countries by holding count:")
    print(df[df.usable].iso.value_counts().head(15).to_string())


if __name__ == "__main__":
    report(load())
