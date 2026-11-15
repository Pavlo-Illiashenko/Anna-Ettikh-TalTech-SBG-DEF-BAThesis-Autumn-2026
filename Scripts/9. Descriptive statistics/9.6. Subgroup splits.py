"""
9.6. Subgroup splits: how valuation ratios vary with firm characteristics, and
how much of their variation is between countries, between sectors and within
them.

What it does
    Two descriptive questions (meeting of 5 November 2026, sections 10.5-10.6
    and 11.2), on tier 3 of 9.1 (provisional model-eligible, ratio > 0):

    1. Splits. For size, ROA, revenue growth, volatility and analyst coverage,
       firms are cut into terciles (low / middle / high) within the sample of
       each ratio, and the median ratio is reported per tercile. Terciles are
       global, so a low-size tercile mixes countries.

    2. Variance decomposition. The log ratio is regressed (OLS) on country
       fixed effects only, sector fixed effects only, both, and both plus the
       five firm variables above (size, ROA, growth, volatility, leverage). The
       R-squared of each says how much of the cross-firm variation in the log
       ratio lines up with country, sector and firm characteristics. This is
       a description of the data, not a test of any hypothesis; countries with
       fewer than MIN_COUNTRY_FIRMS firms are pooled into one 'other' group so
       that tiny countries do not inflate the country R-squared.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.6. Subgroup splits.xlsx
        Terciles     ratio x variable x tercile: firms, median, variable range
        Variance     ratio x model: firms, R-squared, adjusted R-squared
    Output/9. Descriptive statistics/9.6. Subgroup splits/
        Fig 9.6.1 Terciles.png
        Fig 9.6.2 Variance decomposition.png
    Output/9. Descriptive statistics/9.6. Subgroup splits log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.6. Subgroup splits.py"
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.6. Subgroup splits.xlsx"
OUT_LOG = f"{OUT_DIR}/9.6. Subgroup splits log.txt"
FIG_DIR = f"{OUT_DIR}/9.6. Subgroup splits"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
SPLITS = {"size": "Size (total assets)", "roa": "ROA", "growth": "Revenue growth",
          "volatility": "Volatility", "ln_analysts": "Analyst coverage"}
FIRM_VARS = ["size", "roa", "growth", "volatility", "leverage"]
MIN_COUNTRY_FIRMS = 20
MODELS = {
    "country": "log_r ~ C(cty)",
    "sector": "log_r ~ C(sector)",
    "country + sector": "log_r ~ C(cty) + C(sector)",
    "country + sector + firm variables": "log_r ~ C(cty) + C(sector) + " + " + ".join(FIRM_VARS),
}

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
TERCILE_COLORS = ["#86b6ef", "#2a78d6", "#184f95"]          # sequential blue: low, middle, high
MODEL_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6"]  # categorical slots 1-3, 7 kept apart

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def style(ax, grid_axis="y"):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    getattr(ax, f"{grid_axis}axis").grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    log(f"Firms: {len(df):,}")

    terc_rows, var_rows = [], []
    for r, label in RATIOS.items():
        sub = df[df[f"tier3_{r}"] == 1].copy()
        for v, vlabel in SPLITS.items():
            s = sub[[v, r]].dropna()
            s["tercile"] = pd.qcut(s[v], 3, labels=["low", "middle", "high"])
            g = s.groupby("tercile", observed=True)
            t = pd.DataFrame({"firms": g.size(), "median": g[r].median(),
                              "from": g[v].min(), "to": g[v].max()}).reset_index()
            t.insert(0, "variable", vlabel)
            t.insert(0, "ratio", label)
            terc_rows.append(t)

        sub["log_r"] = np.log(sub[r])
        counts = sub["iso3"].value_counts()
        sub["cty"] = np.where(sub["iso3"].map(counts) >= MIN_COUNTRY_FIRMS, sub["iso3"], "other")
        base = sub.dropna(subset=["log_r", "cty", "sector"] + FIRM_VARS)
        for name, formula in MODELS.items():
            fit = smf.ols(formula, data=base).fit()
            var_rows.append({"ratio": label, "model": name, "firms": int(fit.nobs),
                             "r2": fit.rsquared, "adj_r2": fit.rsquared_adj})
    terc = pd.concat(terc_rows, ignore_index=True)
    var = pd.DataFrame(var_rows)
    log("\nMedian ratio by tercile (tier 3):")
    log(terc.pivot_table(index=["ratio", "variable"], columns="tercile", values="median", observed=True)
        [["low", "middle", "high"]].round(2).to_string())
    log("\nShare of variation in the log ratio (R-squared, same firms in every model):")
    log(var.pivot(index="model", columns="ratio", values="r2").reindex(list(MODELS))
        [list(RATIOS.values())].round(3).to_string())

    # Figure 1: tercile medians -----------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), facecolor=SURFACE, sharey=False)
    for ax, label in zip(axes, RATIOS.values()):
        t = terc[terc.ratio == label]
        x = np.arange(len(SPLITS))
        for k, (tc, col) in enumerate(zip(["low", "middle", "high"], TERCILE_COLORS)):
            vals = t[t.tercile == tc].set_index("variable").reindex(list(SPLITS.values()))["median"]
            ax.bar(x + (k - 1) * 0.27, vals, width=0.25, color=col, label=f"{tc} tercile")
        ax.set_xticks(x)
        ax.set_xticklabels([s.replace(" (total assets)", "") for s in SPLITS.values()],
                           rotation=25, ha="right", fontsize=8, color=INK2)
        ax.set_title(f"{label}, median", color=INK, fontsize=10, loc="left")
        style(ax)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=8, ncol=3, loc="lower center")
    fig.suptitle("Faster-growing and more volatile firms carry higher multiples; larger firms lower ones\n"
                 "Median ratio by tercile of each firm characteristic; model-eligible firms",
                 color=INK, fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.06, 1, 0.88))
    fig.savefig(f"{FIG_DIR}/Fig 9.6.1 Terciles.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    # Figure 2: variance decomposition -----------------------------------------
    fig, ax = plt.subplots(figsize=(8, 3.6), facecolor=SURFACE)
    x = np.arange(len(RATIOS))
    for k, (name, col) in enumerate(zip(MODELS, MODEL_COLORS)):
        vals = var[var.model == name].set_index("ratio").reindex(list(RATIOS.values()))["r2"]
        bars = ax.bar(x + (k - 1.5) * 0.2, vals, width=0.18, color=col, label=name)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.2f}", ha="center", va="bottom", fontsize=7, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(list(RATIOS.values()), color=INK2)
    ax.set_ylabel("R-squared of the log ratio", color=INK2, fontsize=8)
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    style(ax)
    n = int(var["firms"].iloc[0])
    ax.set_title("Most variation is within country and sector: together they account for under a fifth\n"
                 f"OLS fixed effects; same firms within each ratio (EV/Sales n = {n:,})",
                 color=INK, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Fig 9.6.2 Variance decomposition.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    with pd.ExcelWriter(OUT_XLSX) as w:
        terc.round(4).to_excel(w, sheet_name="Terciles", index=False)
        var.round(4).to_excel(w, sheet_name="Variance", index=False)
    log(f"\nWrote: {OUT_XLSX}; figures in {FIG_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
