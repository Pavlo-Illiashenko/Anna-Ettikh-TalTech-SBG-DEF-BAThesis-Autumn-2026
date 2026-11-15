"""
12.1. Thesis figures: the final figures of the thesis, without embedded titles
(SGB 2.5.3: the title goes in the caption below the figure, set by the draft).

What it does
    Draws four figures from the outputs of stages 9 and 11, in the thesis's
    numbering and at print size (15.5 cm wide, 300 dpi):
      Figure 1  distribution of the log valuation ratios (9.1, tier 3)
      Figure 2  country medians and interquartile ranges (9.4)
      Figure 3  EV/Sales by country and sector, relative to the sector's global
                median (9.5)
      Figure 4  the tests of record: coefficient and 95% confidence interval of
                H1, H2a and H2b for the three ratios, with the wild bootstrap p (11.1)
    It also writes a caption sheet with each figure's title, time and place,
    sample and source line, for the draft builder.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx                 (sheet Firms)
    Output/9. Descriptive statistics/9.4. Countries and regions.xlsx      (sheet Countries)
    Output/9. Descriptive statistics/9.5. Sectors and country x sector.xlsx (sheets Sectors, Country x sector)
    Output/11. Regressions/11.1. Baseline.xlsx                            (sheet 01_tests_of_record)

Produces:
    Output/12. Thesis figures and dashboard/12.1. Thesis figures/Figure 1.png ... Figure 4.png
    Output/12. Thesis figures and dashboard/12.1. Thesis figures.xlsx   (sheet Captions)
    Output/12. Thesis figures and dashboard/12.1. Thesis figures log.txt

Run from the project folder:  python "Scripts/12. Thesis figures and dashboard/12.1. Thesis figures.py"
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FIRM_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
COUNTRY_XLSX = "Output/9. Descriptive statistics/9.4. Countries and regions.xlsx"
SECTOR_XLSX = "Output/9. Descriptive statistics/9.5. Sectors and country x sector.xlsx"
BASE_XLSX = "Output/11. Regressions/11.1. Baseline.xlsx"
OUT_DIR = "Output/12. Thesis figures and dashboard"
FIG_DIR = f"{OUT_DIR}/12.1. Thesis figures"
OUT_XLSX = f"{OUT_DIR}/12.1. Thesis figures.xlsx"
OUT_LOG = f"{OUT_DIR}/12.1. Thesis figures log.txt"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
WIDTH_IN = 15.5 / 2.54
DPI = 300
MIN_FIRMS_SHOW = 20
HEAT_COUNTRIES = 12
INK, INK2, GRID, SERIES = "#0b0b0b", "#52514e", "#e4e3df", ["#2a78d6", "#eb6834", "#1baf7a"]
DIVERGING = LinearSegmentedColormap.from_list("bgr", ["#e34948", "#f0efec", "#2a78d6"])
SOURCE = "Source: author's calculations based on Yahoo Finance and World Bank data"
PERIOD = "twelve months ending May-August 2026, priced over the following two months"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans"})

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def style(ax, grid="x"):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=7)
    getattr(ax, f"{grid}axis").grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def log_ticks(ax, lo, hi, axis="x"):
    ticks = [t for t in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if lo <= t <= hi]
    getattr(ax, f"set_{axis}ticks")(ticks)
    getattr(ax, f"set_{axis}ticklabels")([f"{t:g}" for t in ticks])
    getattr(ax, f"{axis}axis").set_minor_locator(matplotlib.ticker.NullLocator())


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    firm = pd.read_excel(FIRM_XLSX, sheet_name="Firms")
    captions = []

    # Figure 1 ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH_IN, 2.3))
    ns = []
    for ax, (r, label) in zip(axes, RATIOS.items()):
        s = firm.loc[firm[f"tier3_{r}"] == 1, r]
        lo, hi = s.quantile(0.005), s.quantile(0.995)
        x = np.log(s[(s >= lo) & (s <= hi)])
        ax.hist(x, bins=45, color=SERIES[0], edgecolor="white", linewidth=0.4)
        ax.axvline(np.log(s.median()), color=INK, linewidth=0.9, linestyle="--")
        ax.text(np.log(s.median()), ax.get_ylim()[1] * 0.97, f" median {s.median():.1f}x", fontsize=6.5,
                va="top", color=INK)
        ticks = [t for t in (0.1, 1, 10, 100, 1000) if lo <= t <= hi]
        ax.set_xticks(np.log(ticks))
        ax.set_xticklabels([f"{t:g}" for t in ticks])
        ax.set_title(f"{label} (n = {len(s):,})", fontsize=7.5, loc="left", color=INK)
        style(ax, "y")
        ns.append(len(s))
    axes[0].set_ylabel("firms", fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 1.png", dpi=DPI)
    plt.close(fig)
    captions.append({"figure": 1, "file": "12.1. Thesis figures/Figure 1.png",
                     "title": f"Distribution of valuation ratios, log scale, {PERIOD}",
                     "note": f"Firms with a positive ratio and the variables of the models (EV/Sales {ns[0]:,}, "
                             f"EV/EBITDA {ns[1]:,}, P/E {ns[2]:,}); the 0.5-99.5 percentile range is shown; the "
                             "dashed line is the median.", "source": SOURCE})

    # Figure 2 ------------------------------------------------------------------
    c = pd.read_excel(COUNTRY_XLSX, sheet_name="Countries")
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH_IN, 6.2))
    for ax, label in zip(axes, RATIOS.values()):
        d = c[(c["ratio"] == label) & (c["firms"] >= MIN_FIRMS_SHOW)].sort_values("median")
        y = np.arange(len(d))
        ax.hlines(y, d["p25"], d["p75"], color=SERIES[0], alpha=0.35, linewidth=3)
        ax.plot(d["median"], y, "o", color=SERIES[0], markersize=3)
        ax.set_xscale("log")
        log_ticks(ax, d["p25"].min() * 0.8, d["p75"].max() * 1.2)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{n} ({k})" for n, k in zip(d["country"].str.replace(", Rep.", "").str.replace(
            " SAR, China", ""), d["firms"])], fontsize=5.8, color=INK2)
        ax.set_title(label, fontsize=7.5, loc="left", color=INK)
        style(ax)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 2.png", dpi=DPI)
    plt.close(fig)
    captions.append({"figure": 2, "file": "12.1. Thesis figures/Figure 2.png",
                     "title": f"Valuation ratios by country, {PERIOD}",
                     "note": f"Median (dot) and interquartile range (bar), log scale; countries with at least "
                             f"{MIN_FIRMS_SHOW} firms, number of firms in brackets.", "source": SOURCE})

    # Figure 3 ------------------------------------------------------------------
    cells = pd.read_excel(SECTOR_XLSX, sheet_name="Country x sector")
    ev = cells[cells["ratio"] == "EV/Sales"]
    top = firm[firm["tier3_ev_sales"] == 1]["country"].value_counts().head(HEAT_COUNTRIES).index
    heat = ev[ev["country"].isin(top)].pivot(index="country", columns="sector", values="relative_to_sector").reindex(top)
    nf = ev[ev["country"].isin(top)].pivot(index="country", columns="sector", values="firms").reindex(
        index=heat.index, columns=heat.columns)
    vals = np.log(heat.values.astype(float))
    lim = np.nanmax(np.abs(vals))
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.9))
    im = ax.imshow(vals, cmap=DIVERGING, norm=Normalize(-lim, lim), aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            if not np.isnan(vals[i, j]):
                ax.text(j, i, f"{heat.values[i, j]:.1f}", ha="center", va="center", fontsize=5.5, color=INK)
    ax.set_xticks(range(heat.shape[1]))
    ax.set_xticklabels(heat.columns, rotation=35, ha="right", fontsize=6.5, color=INK2)
    ax.set_yticks(range(heat.shape[0]))
    ax.set_yticklabels([s.replace(", Rep.", "").replace(" SAR, China", "") for s in heat.index], fontsize=6.5,
                       color=INK2)
    for side in ax.spines.values():
        side.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cbt = [t for t in (0.25, 0.5, 1, 2, 4) if abs(np.log(t)) <= lim]
    cb.set_ticks(np.log(cbt))
    cb.set_ticklabels([f"{t:g}x" for t in cbt])
    cb.ax.tick_params(labelsize=6, colors=INK2)
    cb.outline.set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 3.png", dpi=DPI)
    plt.close(fig)
    captions.append({"figure": 3, "file": "12.1. Thesis figures/Figure 3.png",
                     "title": f"EV/Sales by country and sector relative to the sector's global median, {PERIOD}",
                     "note": f"Country median divided by the global median of the same sector; the {HEAT_COUNTRIES} "
                             "countries with most firms; cells with at least 10 firms, blank otherwise. Blue = above "
                             "the sector median, red = below.", "source": SOURCE})

    # Figure 4 ------------------------------------------------------------------
    rec = pd.read_excel(BASE_XLSX, sheet_name="01_tests_of_record")
    labels = {"H1": "H1  control of corruption (M3)", "H2a": "H2a  disclosure index (M4)",
              "H2b": "H2b  ln forecast dispersion (M5)"}
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH_IN, 2.2), sharey=True)
    for ax, (h, lab) in zip(axes, labels.items()):
        d = rec[rec["hypothesis"] == h].set_index("dv").reindex(list(RATIOS.values()))
        y = np.arange(len(d))[::-1]
        for yi, (dv, row), col in zip(y, d.iterrows(), SERIES):
            ax.hlines(yi, row["ci_low"], row["ci_high"], color=col, linewidth=2)
            ax.plot(row["coef"], yi, "o", color=col, markersize=4)
            ax.text(row["coef"], yi - 0.32, f"p = {row['p_wild_bootstrap']:.2f}", fontsize=5.8, color=INK2, ha="center")
        ax.axvline(0, color=INK2, linewidth=0.7)
        if h == "H2b":
            ax.axvspan(-0.05, 0.05, color=GRID, alpha=0.6, linewidth=0)
        ax.set_ylim(-0.6, len(d) - 0.5)
        ax.set_yticks(y)
        ax.set_yticklabels(d.index, fontsize=7, color=INK2)
        ax.set_title(lab, fontsize=7, loc="left", color=INK)
        style(ax)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 4.png", dpi=DPI)
    plt.close(fig)
    captions.append({"figure": 4, "file": "12.1. Thesis figures/Figure 4.png",
                     "title": "Tests of record: coefficients and 95% confidence intervals",
                     "note": "OLS with sector fixed effects and timing dummies; standard errors clustered by country "
                             "(CR1, t(G-1)); p = restricted wild cluster bootstrap p-value (9,999 draws), which governs. "
                             "Grey band in H2b: the +-0.05 equivalence band fixed in the analysis plan.",
                     "source": SOURCE})

    with pd.ExcelWriter(OUT_XLSX) as w:
        pd.DataFrame(captions).to_excel(w, sheet_name="Captions", index=False)
    log(f"Figures 1-4 and captions written to {OUT_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
