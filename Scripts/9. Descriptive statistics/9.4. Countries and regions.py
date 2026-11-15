"""
9.4. Countries and regions: how valuation ratios differ between countries,
and how much of a country gap is only a difference in sector mix.

What it does
    For each ratio (tier 3 of 9.1, provisional model-eligible, ratio > 0) it
    reports per country and per region: firms, median, 25th and 75th
    percentile, and the median of the log ratio. Countries with fewer than
    MIN_FIRMS_SHOW firms are kept in the tables but left out of the figure; the
    regions (Input table) aggregate them.

    Cross-country gaps can be sector composition (meeting of 5 November 2026,
    section 11: the US has more technology firms than Europe). For the United
    States against Western Europe it therefore reports the gap three ways:
      raw            difference of medians
      reweighted     Western Europe's median after reweighting its firms to the
                     US sector mix (each sector's firms weighted by US share /
                     Europe share), compared with the US median
      within-sector  OLS of the log ratio on a US dummy and sector fixed
                     effects, US + Western Europe firms only, robust (HC1) SEs;
                     the US coefficient is the average within-sector log gap
    exp(coefficient) - 1 is reported as a percentage gap. This is a
    description, not a causal estimate.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx    (sheet Firms)
    Input/9. Descriptive statistics/Regions.xlsx             (sheet Regions)

Produces:
    Output/9. Descriptive statistics/9.4. Countries and regions.xlsx
        Countries     country x ratio: firms, p25, median, p75, region
        Regions       region x ratio: the same
        US vs Europe  ratio: raw, reweighted and within-sector gap
        Sector mix    sector shares, US vs Western Europe
    Output/9. Descriptive statistics/9.4. Countries and regions/
        Fig 9.4.1 Country medians.png
        Fig 9.4.2 US vs Western Europe.png
    Output/9. Descriptive statistics/9.4. Countries and regions log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.4. Countries and regions.py"
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
REGIONS_XLSX = "Input/9. Descriptive statistics/Regions.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.4. Countries and regions.xlsx"
OUT_LOG = f"{OUT_DIR}/9.4. Countries and regions log.txt"
FIG_DIR = f"{OUT_DIR}/9.4. Countries and regions"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
MIN_FIRMS_SHOW = 20
SURFACE, INK, INK2, GRID, SERIES1, SERIES2 = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6", "#eb6834"

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def group_stats(df, by, ratio):
    g = df.groupby(by)[ratio]
    t = pd.DataFrame({"firms": g.size(), "p25": g.quantile(0.25), "median": g.median(),
                      "p75": g.quantile(0.75), "median_log": g.apply(lambda s: np.log(s).median())})
    t.insert(0, "ratio", RATIOS[ratio])
    return t.reset_index()


def weighted_median(values, weights):
    order = np.argsort(values)
    v, w = np.asarray(values)[order], np.asarray(weights)[order]
    cum = np.cumsum(w) / w.sum()
    return v[np.searchsorted(cum, 0.5)]


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    reg = pd.read_excel(REGIONS_XLSX, sheet_name="Regions")
    assert reg["iso3"].is_unique
    missing = set(df["iso3"].dropna()) - set(reg["iso3"])
    assert not missing, f"countries without a region: {missing}"
    df = df.merge(reg[["iso3", "region"]], on="iso3", how="left")
    log(f"Firms: {len(df):,}; regions: {reg['region'].nunique()}")

    countries, regions, gaps, mix_rows = [], [], [], []
    for r in RATIOS:
        sub = df[df[f"tier3_{r}"] == 1].copy()
        c = group_stats(sub, ["iso3", "country", "region"], r)
        countries.append(c)
        regions.append(group_stats(sub, ["region"], r))

        us = sub[sub["iso3"] == "USA"]
        eu = sub[sub["region"] == "Western Europe"]
        us_share = us["sector"].value_counts(normalize=True)
        eu_share = eu["sector"].value_counts(normalize=True)
        w = eu["sector"].map(us_share / eu_share).fillna(0)
        both = pd.concat([us.assign(us=1), eu.assign(us=0)])
        both["log_r"] = np.log(both[r])
        fit = smf.ols("log_r ~ us + C(sector)", data=both).fit(cov_type="HC1")
        raw_gap = us[r].median() / eu[r].median() - 1
        rw_gap = us[r].median() / weighted_median(eu[r], w) - 1
        within = np.exp(fit.params["us"]) - 1
        gaps.append({"ratio": RATIOS[r], "us_firms": len(us), "europe_firms": len(eu),
                     "us_median": us[r].median(), "europe_median": eu[r].median(),
                     "europe_median_us_sector_mix": weighted_median(eu[r], w),
                     "gap_raw_pct": 100 * raw_gap, "gap_reweighted_pct": 100 * rw_gap,
                     "gap_within_sector_pct": 100 * within,
                     "within_sector_coef": fit.params["us"], "within_sector_se": fit.bse["us"],
                     "within_sector_p": fit.pvalues["us"]})
        if r == "ev_sales":
            mix = pd.DataFrame({"us_share": us_share, "western_europe_share": eu_share}).fillna(0)
            mix_rows.append(mix.sort_values("us_share", ascending=False).round(3))

    countries = pd.concat(countries, ignore_index=True)
    regions = pd.concat(regions, ignore_index=True)
    gaps = pd.DataFrame(gaps)
    log("\nUS vs Western Europe (tier 3):")
    log(gaps[["ratio", "us_firms", "europe_firms", "us_median", "europe_median", "gap_raw_pct",
              "gap_reweighted_pct", "gap_within_sector_pct", "within_sector_p"]].round(3).to_string(index=False))
    log("\nRegions, median by ratio (firms):")
    piv = regions.pivot(index="region", columns="ratio", values="median").round(2)
    piv["firms_ev_sales"] = regions[regions.ratio == "EV/Sales"].set_index("region")["firms"]
    log(piv.sort_values("EV/Sales", ascending=False).to_string())

    # Figure 1: country medians with IQR, three panels -------------------------
    fig, axes = plt.subplots(1, 3, figsize=(12, 9), facecolor=SURFACE, sharey=False)
    for ax, (r, label) in zip(axes, RATIOS.items()):
        c = countries[(countries["ratio"] == label) & (countries["firms"] >= MIN_FIRMS_SHOW)]
        c = c.sort_values("median")
        y = np.arange(len(c))
        ax.hlines(y, c["p25"], c["p75"], color=SERIES1, alpha=0.35, linewidth=4)
        ax.plot(c["median"], y, "o", color=SERIES1, markersize=5)
        ax.set_xscale("log")
        ticks = [t for t in (0.3, 0.5, 1, 2, 3, 5, 10, 20, 30, 50, 100)
                 if c["p25"].min() * 0.8 <= t <= c["p75"].max() * 1.2]
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{t:g}" for t in ticks])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.set_yticks(y)
        ax.set_yticklabels([f"{n} ({k})" for n, k in zip(c["country"], c["firms"])], fontsize=7.5, color=INK2)
        ax.set_title(label, color=INK, fontsize=10, loc="left")
        style(ax)
    fig.suptitle(f"Country medians spread widely for every ratio\nMedian (dot) and interquartile range (bar); "
                 f"countries with at least {MIN_FIRMS_SHOW} model-eligible firms, firms in brackets; log scale",
                 color=INK, fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(f"{FIG_DIR}/Fig 9.4.1 Country medians.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    # Figure 2: US vs Western Europe gap, raw vs sector-adjusted ----------------
    fig, ax = plt.subplots(figsize=(7, 3.4), facecolor=SURFACE)
    y = np.arange(len(gaps))
    ax.barh(y + 0.18, gaps["gap_raw_pct"], height=0.34, color=SERIES1, label="raw (difference of medians)")
    ax.barh(y - 0.18, gaps["gap_within_sector_pct"], height=0.34, color=SERIES2,
            label="within sector (sector fixed effects)")
    for yi, a, b in zip(y, gaps["gap_raw_pct"], gaps["gap_within_sector_pct"]):
        ax.text(a, yi + 0.18, f" {a:+.0f}%", va="center", fontsize=8, color=INK)
        ax.text(b, yi - 0.18, f" {b:+.0f}%", va="center", fontsize=8, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(gaps["ratio"], color=INK2)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
    ax.set_xlim(0, max(gaps["gap_raw_pct"].max(), gaps["gap_within_sector_pct"].max()) * 1.15)
    ax.set_xlabel("US median above Western Europe, %", color=INK2, fontsize=8)
    style(ax)
    ax.set_title("US premium over Western Europe, raw and within sector\n"
                 f"Model-eligible firms: US {int(gaps['us_firms'].iloc[0]):,}, Western Europe "
                 f"{int(gaps['europe_firms'].iloc[0]):,} (EV/Sales)", color=INK, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Fig 9.4.2 US vs Western Europe.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    with pd.ExcelWriter(OUT_XLSX) as w:
        countries.round(4).to_excel(w, sheet_name="Countries", index=False)
        regions.round(4).to_excel(w, sheet_name="Regions", index=False)
        gaps.round(4).to_excel(w, sheet_name="US vs Europe", index=False)
        mix_rows[0].to_excel(w, sheet_name="Sector mix")
    log(f"\nWrote: {OUT_XLSX}; figures in {FIG_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
