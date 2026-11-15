"""
9.3. Distributions: what the valuation ratios and the explanatory variables
look like, beyond their means.

What it does
    Means alone hide skewness and extreme dispersion (meeting of 5 November
    2026, section 10.5). For each ratio this step reports n, mean, standard
    deviation, skewness and the 1-5-10-25-50-75-90-95-99 percentiles, on two
    tiers of 9.1: tier 2 (the ratio exists) and tier 3 (provisional
    model-eligible, ratio > 0). The ratios are reported in levels and in
    natural logs, because the planned regressions use log ratios.

    It does the same for the firm-level and country-level explanatory variables
    on the tier-3 sample of each ratio, and draws one histogram of the log
    ratio per ratio (tier 3) with the median marked.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.3. Distributions.xlsx
        Ratios        ratio x tier x scale: n, mean, sd, skew, percentiles
        Explanatory   variable x ratio sample (tier 3): the same
    Output/9. Descriptive statistics/9.3. Distributions/
        Fig 9.3.1 Log ratio histograms.png
    Output/9. Descriptive statistics/9.3. Distributions log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.3. Distributions.py"
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.3. Distributions.xlsx"
OUT_LOG = f"{OUT_DIR}/9.3. Distributions log.txt"
FIG_DIR = f"{OUT_DIR}/9.3. Distributions"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
EXPLANATORY = ["size", "leverage", "roa", "growth", "volatility", "risk_z", "ln_analysts", "ln_dispersion",
               "held_by_institutions", "held_by_insiders", "governance_risk",
               "ln_gdppc_last", "ln_gdppc_avg5", "ln_gdppc_avg10", "growth_last", "growth_avg5", "growth_avg10",
               "inflation_last", "inflation_avg5", "inflation_avg10", "gdppc_vol10", "growth_vol10",
               "inflation_vol10", "corruption_last", "corruption_avg5", "disclosure_last", "disclosure_avg5"]
PCTS = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]

# chart style (dataviz reference palette, light surface)
SURFACE, INK, INK2, GRID, SERIES1 = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6"

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def describe(s):
    s = s.dropna()
    row = {"n": len(s), "mean": s.mean(), "sd": s.std(), "skew": s.skew()}
    for p in PCTS:
        row[f"p{int(p * 100)}"] = s.quantile(p)
    return row


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    log(f"Firms: {len(df):,} ({IN_XLSX})")

    rows = []
    for r, label in RATIOS.items():
        for tier in (2, 3):
            s = df.loc[df[f"tier{tier}_{r}"] == 1, r]
            rows.append({"ratio": label, "tier": tier, "scale": "level", **describe(s)})
            pos = s[s > 0]
            rows.append({"ratio": label, "tier": tier, "scale": "log (ratio > 0)", **describe(np.log(pos))})
    ratios = pd.DataFrame(rows)
    log("\nRatios (tier 2 = ratio exists, tier 3 = provisional model-eligible):")
    log(ratios[["ratio", "tier", "scale", "n", "mean", "sd", "skew", "p1", "p50", "p99"]]
        .round(3).to_string(index=False))

    rows = []
    for r, label in RATIOS.items():
        sub = df[df[f"tier3_{r}"] == 1]
        for v in EXPLANATORY:
            rows.append({"ratio_sample": label, "variable": v, **describe(sub[v])})
    expl = pd.DataFrame(rows)

    # Figure: histograms of log ratios, tier 3 ---------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), facecolor=SURFACE)
    for ax, (r, label) in zip(axes, RATIOS.items()):
        s = np.log(df.loc[df[f"tier3_{r}"] == 1, r])
        lo, hi = s.quantile(0.005), s.quantile(0.995)
        inside = s[(s >= lo) & (s <= hi)]
        ax.hist(inside, bins=50, color=SERIES1, edgecolor=SURFACE, linewidth=0.6)
        ax.set_xlim(lo - 0.2, hi + 0.2)
        med = s.median()
        ax.axvline(med, color=INK, linewidth=1.2, linestyle="--")
        ax.text(med, ax.get_ylim()[1] * 0.97, f"  median {np.exp(med):.1f}x", color=INK, fontsize=9, va="top")
        ax.set_title(f"{label}, n = {len(s):,}", color=INK, fontsize=10, loc="left")
        ticks = [0.01, 0.1, 1, 10, 100, 1000]
        ticks = [t for t in ticks if lo - 0.2 <= np.log(t) <= hi + 0.2]
        ax.set_xticks(np.log(ticks))
        ax.set_xticklabels([f"{t:g}" for t in ticks])
        style(ax)
    axes[0].set_ylabel("firms", color=INK2, fontsize=9)
    fig.suptitle("Valuation ratios are right-skewed in levels and roughly symmetric in logs\n"
                 "Provisional model-eligible firms, twelve months ending May-Aug 2026; log scale, "
                 "0.5-99.5 percentile range shown",
                 color=INK, fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(f"{FIG_DIR}/Fig 9.3.1 Log ratio histograms.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    with pd.ExcelWriter(OUT_XLSX) as w:
        ratios.round(4).to_excel(w, sheet_name="Ratios", index=False)
        expl.round(4).to_excel(w, sheet_name="Explanatory", index=False)
    log(f"\nWrote: {OUT_XLSX}; figure in {FIG_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
