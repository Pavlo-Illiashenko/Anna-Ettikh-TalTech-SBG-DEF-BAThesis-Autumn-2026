"""Step 5 - coverage metrics, tables and charts for the feasibility memo.

Usage: 05_coverage.py [input.csv]   (default: full_raw.csv)

P/E is `trailingPE`, not `marketCap / trailingEps`. The latter mixes units - a
company-level numerator over a per-share denominator - and returned a median of
7.9bn. It was harmless while P/E was only used as a present/positive flag, but
the ratio itself was meaningless. `trailingPE` is already in the pull.
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import config
import countrykey
from markets import region_of_country_name

# (numerator, denominator) or (field, None) for a ratio Yahoo reports directly.
DV = {
    "EV/Sales":  ("enterpriseValue", "totalRevenue"),
    "EV/EBITDA": ("enterpriseValue", "ebitda"),
    "P/E":       ("trailingPE", None),
}
FIELDS = ["marketCap", "enterpriseValue", "totalRevenue", "ebitda", "trailingEps",
          "trailingPE", "totalDebt", "revenueGrowth", "profitMargins",
          "returnOnAssets", "sector", "country", "currency"]


def _flags(df):
    for dv, (num, den) in DV.items():
        if den is None:
            v = pd.to_numeric(df[num], errors="coerce")
            df[f"has::{dv}"] = v.notna()
            df[f"ok::{dv}"] = v > 0
            continue
        # Enterprise value must itself be positive: a negative EV (net cash above
        # market cap) makes the multiple uninterpretable even on positive sales.
        both = df[num].notna() & df[den].notna()
        pos = (pd.to_numeric(df[den], errors="coerce") > 0) & \
              (pd.to_numeric(df[num], errors="coerce") > 0)
        df[f"has::{dv}"] = both
        df[f"ok::{dv}"] = both & pos
    df["is_financial"] = df.sector.astype(str).str.contains(
        "Financial", case=False, na=False)
    # Authoritative region comes from Yahoo's own country, because an ISIN gives
    # legal domicile (Cayman, Bermuda) rather than where the firm operates.
    df["region"] = df.country.map(region_of_country_name)
    df.loc[df.region.eq("Other/Unmapped") | df.country.isna(), "region"] = \
        df.region_isin
    return df


def tables(df, info):
    # `df` arrives resolved-only and repaired, so the pre-filter counts come from
    # `info` rather than from the frame itself.
    res = df.copy()
    out = {}

    out["01_headline"] = pd.DataFrame([{
        "holdings_in_scope": info["rows_in"],
        "resolved_on_yahoo": info["resolved"],
        "resolution_rate": round(info["resolved"] / info["rows_in"], 4),
        "nvdr_duplicates_dropped": info["n_nvdr"],
        "inf_values_coerced": info["n_inf"],
        "firms_in_cross_section": info["n_firms"],
        **{f"complete_{k}": round(res[f'ok::{k}'].mean(), 4) for k in DV},
    }]).T.rename(columns={0: "value"})

    raw = info["_raw"]
    out["02_resolution_by_region"] = (
        raw.groupby("region_isin").agg(n=("ticker", "size"),
                                       resolved=("resolved", "sum"))
           .assign(rate=lambda t: (t.resolved / t.n).round(4)))

    out["03_field_coverage"] = pd.DataFrame({
        "non_null_rate": {f: round(res[f].notna().mean(), 4)
                          for f in FIELDS if f in res}}).sort_values("non_null_rate")

    rows = []
    for dv in DV:
        num, den = DV[dv]
        rows.append({
            "dependent_variable": dv,
            "both_fields_present": round(res[f"has::{dv}"].mean(), 4),
            "usable": round(res[f"ok::{dv}"].mean(), 4),
            "n_usable": int(res[f"ok::{dv}"].sum()),
            "lost_to_missing": round((~res[f"has::{dv}"]).mean(), 4),
            "lost_to_neg_or_zero": round(
                (res[f"has::{dv}"] & ~res[f"ok::{dv}"]).mean(), 4),
            "usable_ex_financials": round(
                res.loc[~res.is_financial, f"ok::{dv}"].mean(), 4),
            "n_usable_ex_financials": int(
                res.loc[~res.is_financial, f"ok::{dv}"].sum()),
        })
    out["04_dv_usability"] = pd.DataFrame(rows).set_index("dependent_variable")

    reg = res.groupby("region")[[f"ok::{k}" for k in DV]].mean().round(4)
    reg.insert(0, "n", res.groupby("region").size())
    out["05_dv_by_region"] = reg
    out["06_dv_by_sample"] = res.groupby("sample")[
        [f"ok::{k}" for k in DV]].mean().round(4)
    out["07_suffix_used"] = (res.suffix_used.value_counts()
                             .rename("holdings").to_frame())
    return out


def charts(t):
    fc = t["03_field_coverage"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.barh(fc.index, fc.non_null_rate * 100, color="#4C72B0")
    ax.set_xlabel("% of resolved holdings with a non-null value")
    ax.set_xlim(0, 100)
    ax.set_title("Yahoo Finance field coverage")
    ax.grid(axis="x", alpha=.3)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "fig1_field_coverage.png", dpi=200)
    plt.close(fig)

    # Strata with fewer than 10 resolved firms are too thin to plot honestly.
    reg = t["05_dv_by_region"]
    reg = reg[reg.n >= 10]
    r = reg.drop(columns="n") * 100
    r.index = [f"{i}\n(n={int(n)})" for i, n in zip(reg.index, reg.n)]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    r.plot(kind="bar", ax=ax, color=["#4C72B0", "#DD8452", "#55A868"])
    ax.set_ylabel("% usable")
    ax.set_ylim(0, 100)
    ax.set_title("Usable observations per dependent variable, by region")
    ax.legend([c.split("::")[1] for c in r.columns], frameon=False)
    ax.grid(axis="y", alpha=.3)
    plt.xticks(rotation=0, fontsize=8)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "fig2_dv_by_region.png", dpi=200)
    plt.close(fig)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "full_raw.csv"
    path = config.OUTPUT_DIR / src
    raw = pd.read_csv(path, low_memory=False)
    df, info = countrykey.repaired(df=raw, vintage=False, verbose=True)
    info["_raw"] = raw
    print(f"read {path.name}: {info['rows_in']} rows")

    df = _flags(df)
    t = tables(df, info)
    stem = "coverage_tables" if src == "full_raw.csv" else f"coverage_{path.stem}"
    out = config.OUTPUT_DIR / f"{stem}.xlsx"
    with pd.ExcelWriter(out) as xl:
        for name, tab in t.items():
            tab.to_excel(xl, sheet_name=name[:31])
    charts(t)
    for name, tab in t.items():
        print(f"\n===== {name} =====")
        print(tab.to_string())
    print(f"\nwrote {out} and 2 figures")


if __name__ == "__main__":
    main()
