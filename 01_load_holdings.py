"""Step 1 - load the fund holdings file and normalise it.

Issuer holdings files vary (preamble rows, differing column names), so the
loader sniffs the header row and maps columns by keyword rather than assuming
a fixed layout. Writes output/holdings_clean.csv and prints the universe stats
that go into the memo.
"""
import sys
import pandas as pd
import config
from markets import region_of

WANT = {
    "ticker":  ["ticker", "symbol"],
    "name":    ["name", "security", "issuer", "description"],
    "country": ["country", "location", "market"],
    "sector":  ["sector", "industry"],
    "value":   ["market value", "marketvalue", "value", "base market value"],
    "weight":  ["% of fund", "weight", "% of net", "percent"],
}


def _find_header(path, nrows=30):
    """Return the row index that looks like the real header.

    Read with a wide fixed column count so a 1-cell preamble row cannot make
    pandas infer a 1-column file and swallow the real header.
    """
    if path.suffix.lower() in (".xlsx", ".xls"):
        probe = pd.read_excel(path, nrows=nrows, header=None, dtype=str)
    else:
        probe = pd.read_csv(path, nrows=nrows, header=None, dtype=str,
                            names=range(40), engine="python",
                            on_bad_lines="skip", encoding_errors="replace")
    best, best_hits = 0, -1
    for i in range(len(probe)):
        cells = [str(c).strip().lower() for c in probe.iloc[i].tolist()
                 if str(c) != "nan"]
        hits = sum(any(any(k in c for k in keys) for c in cells)
                   for keys in WANT.values())
        if hits > best_hits:
            best, best_hits = i, hits
    return best


def load(path=None):
    path = path or config.HOLDINGS_FILE
    if not path.exists():
        sys.exit(f"Holdings file not found: {path}\n"
                 f"Download the VT holdings file and save it there.")

    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, dtype=str)
        if not any("ticker" in str(c).lower() or "symbol" in str(c).lower() for c in df.columns):
            df = pd.read_excel(path, dtype=str, header=_find_header(path))
    else:
        df = pd.read_csv(path, dtype=str, header=_find_header(path),
                         on_bad_lines="skip", encoding_errors="replace")

    df.columns = [str(c).strip() for c in df.columns]
    lower = {c: c.lower() for c in df.columns}

    colmap = {}
    for want, keys in WANT.items():
        for c in df.columns:
            if any(k in lower[c] for k in keys):
                colmap[want] = c
                break

    missing = [k for k in ("ticker", "country") if k not in colmap]
    if missing:
        sys.exit(f"Could not find column(s) {missing} in {path.name}.\n"
                 f"Columns present: {list(df.columns)}")

    out = pd.DataFrame({k: df[c] for k, c in colmap.items()})
    for k in WANT:
        if k not in out:
            out[k] = pd.NA

    out["ticker"] = out["ticker"].astype(str).str.strip().str.upper()
    out["country"] = out["country"].astype(str).str.strip()
    out["region"] = out["country"].map(region_of)

    for num in ("value", "weight"):
        out[num] = pd.to_numeric(
            out[num].astype(str).str.replace(r"[^0-9.\-]", "", regex=True),
            errors="coerce")

    bad = {"", "NAN", "NONE", "--", "-", "CASH", "USD"}
    out["has_ticker"] = ~out["ticker"].isin(bad) & out["ticker"].notna()

    out.to_csv(config.OUTPUT_DIR / "holdings_clean.csv", index=False)
    return out


def report(df):
    print(f"Source file      : {config.HOLDINGS_FILE.name}")
    print(f"Rows             : {len(df):,}")
    print(f"With usable ticker: {int(df.has_ticker.sum()):,} "
          f"({df.has_ticker.mean():.1%})")
    print(f"Countries        : {df.loc[df.has_ticker, 'country'].nunique()}")
    print(f"Unmapped markets : "
          f"{df.loc[df.has_ticker & (df.region == 'Other/Unmapped'), 'country'].nunique()}")
    print("\nHoldings by region:")
    print(df[df.has_ticker].region.value_counts().to_string())
    unmapped = sorted(df.loc[df.has_ticker & (df.region == "Other/Unmapped"),
                             "country"].unique())
    if unmapped:
        print("\nCountries with no Yahoo suffix mapping:", ", ".join(unmapped))


if __name__ == "__main__":
    report(load())
