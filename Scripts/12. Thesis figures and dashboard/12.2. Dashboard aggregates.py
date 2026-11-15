"""
12.2. Dashboard aggregates: the only data the public dashboard may contain.

What it does
    The dashboard is published as a web page. The raw downloads (Yahoo Finance,
    World Bank) may not be republished, so the page is built only from group
    statistics (meeting of 5 November 2026, section 18.5):
      - per ratio: medians and quartiles by country, region, sector and
        country x sector, each with its number of firms;
      - histogram counts of the log ratio (tails folded into the end bins);
      - the US vs Western Europe gaps (9.4), the variance decomposition and the
        tercile medians (9.6).
    The firms are tier 3 of 9.1 (provisional model-eligible), as in stage 9.

    Disclosure rule, enforced by an automated test before the file is written:
      - no group statistic from fewer than MIN_CELL firms (such groups are dropped);
      - no firm-level field (ticker, name, any single firm's value);
      - no string in the file equals a ticker or company name of the firm table.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx              (sheet Firms)
    Input/9. Descriptive statistics/Regions.xlsx                       (sheet Regions)
    Output/9. Descriptive statistics/9.4. Countries and regions.xlsx   (sheet US vs Europe)
    Output/9. Descriptive statistics/9.6. Subgroup splits.xlsx         (sheets Terciles, Variance)

Produces:
    Output/12. Thesis figures and dashboard/12.2. Dashboard aggregates.json
    Output/12. Thesis figures and dashboard/12.2. Dashboard aggregates log.txt

Run from the project folder:  python "Scripts/12. Thesis figures and dashboard/12.2. Dashboard aggregates.py"
"""

import json
import os

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FIRM_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
REGIONS_XLSX = "Input/9. Descriptive statistics/Regions.xlsx"
COUNTRY_XLSX = "Output/9. Descriptive statistics/9.4. Countries and regions.xlsx"
SPLITS_XLSX = "Output/9. Descriptive statistics/9.6. Subgroup splits.xlsx"
OUT_DIR = "Output/12. Thesis figures and dashboard"
OUT_JSON = f"{OUT_DIR}/12.2. Dashboard aggregates.json"
OUT_LOG = f"{OUT_DIR}/12.2. Dashboard aggregates log.txt"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
MIN_CELL = 10
BIN_WIDTH = 0.25        # in log units
FORBIDDEN_KEYS = {"symbol", "yahoo_name", "ticker", "name", "isin"}

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def groups(df, by, r):
    g = df.groupby(by)[r]
    t = pd.DataFrame({"n": g.size(), "p25": g.quantile(0.25), "median": g.median(), "p75": g.quantile(0.75)})
    t = t[t["n"] >= MIN_CELL].reset_index()
    return [{k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else (int(v) if isinstance(v, (int, np.integer)) else v))
             for k, v in row.items()} for row in t.to_dict("records")]


def histogram(s):
    x = np.log(s)
    lo, hi = np.floor(x.quantile(0.01) / BIN_WIDTH) * BIN_WIDTH, np.ceil(x.quantile(0.99) / BIN_WIDTH) * BIN_WIDTH
    x = x.clip(lo, hi - 1e-9)
    edges = np.arange(lo, hi + BIN_WIDTH / 2, BIN_WIDTH)
    counts, _ = np.histogram(x, bins=edges)
    return {"log_edges": [round(float(e), 4) for e in edges], "counts": [int(c) for c in counts],
            "note": "tails beyond the 1st and 99th percentile are counted in the end bins"}


def check(obj, names, path="$"):
    """The disclosure test: raises if a rule is broken."""
    if isinstance(obj, dict):
        bad = FORBIDDEN_KEYS & set(obj)
        assert not bad, f"firm-level key {bad} at {path}"
        if "n" in obj:
            assert obj["n"] >= MIN_CELL, f"cell with n = {obj['n']} < {MIN_CELL} at {path}"
        for k, v in obj.items():
            check(v, names, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check(v, names, f"{path}[{i}]")
    elif isinstance(obj, str):
        assert obj not in names, f"firm identifier '{obj}' at {path}"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_excel(FIRM_XLSX, sheet_name="Firms")
    reg = pd.read_excel(REGIONS_XLSX, sheet_name="Regions")
    df = df.merge(reg[["iso3", "region"]], on="iso3", how="left")
    df["country"] = df["country"].str.replace(", Rep.", "", regex=False).str.replace(" SAR, China", "", regex=False)

    out = {"title": "Valuation multiples around the world",
           "period": "Trailing twelve months ending May-August 2026; average price over the two calendar months after",
           "universe": "Vanguard Total World Stock ETF holdings, 31 August 2026; Yahoo Finance and World Bank data",
           "sample": "Firms with a positive ratio and the variables of the thesis models (provisional)",
           "min_cell": MIN_CELL, "ratios": {}}
    for r, label in RATIOS.items():
        s = df[df[f"tier3_{r}"] == 1]
        cells = groups(s, ["country", "sector"], r)
        sector_median = s.groupby("sector")[r].median()
        for c in cells:
            c["relative_to_sector"] = round(float(c["median"] / sector_median[c["sector"]]), 4)
        out["ratios"][label] = {
            "n": int(len(s)), "median": round(float(s[r].median()), 4),
            "countries": groups(s, ["country", "region"], r),
            "regions": groups(s, ["region"], r),
            "sectors": groups(s, ["sector"], r),
            "country_sector": cells,
            "histogram": histogram(s[r]),
        }
        log(f"{label}: {len(s):,} firms; {len(out['ratios'][label]['countries'])} countries, "
            f"{len(cells)} country x sector cells with n >= {MIN_CELL}")

    gaps = pd.read_excel(COUNTRY_XLSX, sheet_name="US vs Europe")
    out["us_vs_western_europe"] = [{"ratio": g["ratio"], "n": int(min(g["us_firms"], g["europe_firms"])),
                                    "gap_raw_pct": round(float(g["gap_raw_pct"]), 1),
                                    "gap_within_sector_pct": round(float(g["gap_within_sector_pct"]), 1)}
                                   for _, g in gaps.iterrows()]
    var = pd.read_excel(SPLITS_XLSX, sheet_name="Variance")
    out["variance_explained"] = [{"ratio": v["ratio"], "model": v["model"], "n": int(v["firms"]),
                                  "r2": round(float(v["r2"]), 3)} for _, v in var.iterrows()]
    terc = pd.read_excel(SPLITS_XLSX, sheet_name="Terciles")
    out["terciles"] = [{"ratio": t["ratio"], "variable": t["variable"], "tercile": t["tercile"], "n": int(t["firms"]),
                        "median": round(float(t["median"]), 4)} for _, t in terc.iterrows()]

    names = set(df["symbol"].astype(str)) | set(df["yahoo_name"].dropna().astype(str))
    check(out, names)
    log("Disclosure test passed: no firm-level field, no identifier, every cell n >= "
        f"{MIN_CELL}")
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    log(f"Wrote: {OUT_JSON} ({os.path.getsize(OUT_JSON) / 1024:.0f} KB)")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
