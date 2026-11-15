"""
9.5. Sectors and country x sector: valuation levels by sector, and how one
sector is valued in different countries.

What it does
    For each ratio (tier 3 of 9.1, provisional model-eligible, ratio > 0):
      - sector medians and interquartile ranges, with firms;
      - a country x sector table of medians, only for cells with at least
        MIN_CELL firms (smaller cells are blank, not shown as numbers);
      - for EV/Sales, a heat-map of that table for the countries with the most
        model-eligible firms, coloured by the log of the median relative to the
        sector's global median (blue = above, red = below, grey = equal), so
        that each cell answers: is this sector valued higher or lower here than
        the same sector elsewhere?

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.5. Sectors and country x sector.xlsx
        Sectors            sector x ratio: firms, p25, median, p75
        Country x sector   ratio x country x sector: firms, median, median relative to sector
    Output/9. Descriptive statistics/9.5. Sectors and country x sector/
        Fig 9.5.1 Sector medians.png
        Fig 9.5.2 EV-Sales country x sector.png
    Output/9. Descriptive statistics/9.5. Sectors and country x sector log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.5. Sectors and country x sector.py"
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
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.5. Sectors and country x sector.xlsx"
OUT_LOG = f"{OUT_DIR}/9.5. Sectors and country x sector log.txt"
FIG_DIR = f"{OUT_DIR}/9.5. Sectors and country x sector"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
MIN_CELL = 10            # smallest country x sector cell that gets a median
HEATMAP_COUNTRIES = 14   # countries with most model-eligible EV/Sales firms

SURFACE, INK, INK2, GRID, SERIES1 = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6"
DIVERGING = LinearSegmentedColormap.from_list("bgr", ["#e34948", "#f0efec", "#2a78d6"])

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def style(ax, grid_axis="x"):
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

    sectors, cells = [], []
    for r, label in RATIOS.items():
        sub = df[(df[f"tier3_{r}"] == 1)]
        g = sub.groupby("sector")[r]
        s = pd.DataFrame({"firms": g.size(), "p25": g.quantile(0.25), "median": g.median(),
                          "p75": g.quantile(0.75)}).reset_index()
        s.insert(0, "ratio", label)
        sectors.append(s)
        g = sub.groupby(["iso3", "country", "sector"])[r]
        c = pd.DataFrame({"firms": g.size(), "median": g.median()}).reset_index()
        c = c[c["firms"] >= MIN_CELL].copy()
        c = c.merge(s[["sector", "median"]].rename(columns={"median": "sector_median"}), on="sector")
        c["relative_to_sector"] = c["median"] / c["sector_median"]
        c.insert(0, "ratio", label)
        cells.append(c)
    sectors = pd.concat(sectors, ignore_index=True)
    cells = pd.concat(cells, ignore_index=True)
    log("\nSector medians (tier 3):")
    log(sectors.pivot(index="sector", columns="ratio", values="median")[list(RATIOS.values())]
        .sort_values("EV/Sales", ascending=False).round(2).to_string())
    log(f"\nCountry x sector cells with at least {MIN_CELL} firms: "
        + ", ".join(f"{k} {v}" for k, v in cells.groupby("ratio").size().items()))

    # Figure 1: sector medians, three panels ------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), facecolor=SURFACE)
    order = sectors[sectors.ratio == "P/E"].sort_values("median")["sector"].tolist()
    for ax, label in zip(axes, RATIOS.values()):
        s = sectors[sectors.ratio == label].set_index("sector").reindex(order).dropna(subset=["median"])
        y = np.arange(len(s))
        ax.hlines(y, s["p25"], s["p75"], color=SERIES1, alpha=0.35, linewidth=4)
        ax.plot(s["median"], y, "o", color=SERIES1, markersize=5)
        ax.set_xscale("log")
        lo, hi = s["p25"].min() * 0.8, s["p75"].max() * 1.2
        ticks = [t for t in (0.3, 0.5, 1, 2, 3, 5, 10, 20, 30, 50, 100) if lo <= t <= hi]
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{t:g}" for t in ticks])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.set_yticks(y)
        ax.set_yticklabels([f"{i} ({int(k)})" for i, k in zip(s.index, s["firms"])], fontsize=8, color=INK2)
        ax.set_title(label, color=INK, fontsize=10, loc="left")
        style(ax)
    fig.suptitle("Sector medians differ by a factor of three to four within each ratio\n"
                 "Median (dot) and interquartile range (bar); model-eligible firms in brackets; log scale; "
                 "financial firms have no EV ratios",
                 color=INK, fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(f"{FIG_DIR}/Fig 9.5.1 Sector medians.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    # Figure 2: EV/Sales country x sector heat-map ------------------------------
    ev = cells[cells.ratio == "EV/Sales"]
    top = (df[df["tier3_ev_sales"] == 1]["country"].value_counts().head(HEATMAP_COUNTRIES).index)
    heat = ev[ev["country"].isin(top)].pivot(index="country", columns="sector", values="relative_to_sector")
    nfirm = ev[ev["country"].isin(top)].pivot(index="country", columns="sector", values="firms")
    heat = heat.reindex(top)
    nfirm = nfirm.reindex(index=heat.index, columns=heat.columns)
    vals = np.log(heat.values.astype(float))
    lim = np.nanmax(np.abs(vals))
    fig, ax = plt.subplots(figsize=(11, 6), facecolor=SURFACE)
    im = ax.imshow(vals, cmap=DIVERGING, norm=Normalize(-lim, lim), aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            if not np.isnan(vals[i, j]):
                ax.text(j, i, f"{heat.values[i, j]:.1f}x\n({int(nfirm.values[i, j])})", ha="center",
                        va="center", fontsize=6.5, color=INK)
    ax.set_xticks(range(heat.shape[1]))
    ax.set_xticklabels(heat.columns, rotation=35, ha="right", fontsize=8, color=INK2)
    ax.set_yticks(range(heat.shape[0]))
    ax.set_yticklabels(heat.index, fontsize=8, color=INK2)
    for side in ax.spines.values():
        side.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb_ticks = [t for t in (0.25, 0.5, 1, 2, 4) if abs(np.log(t)) <= lim]
    cb.set_ticks(np.log(cb_ticks))
    cb.set_ticklabels([f"{t:g}x" for t in cb_ticks])
    cb.ax.tick_params(labelsize=7, colors=INK2)
    cb.outline.set_visible(False)
    ax.set_title("EV/Sales: the same sector is valued very differently across countries\n"
                 f"Country median relative to the sector's global median; cells with at least {MIN_CELL} "
                 "model-eligible firms (in brackets); blank = fewer", color=INK, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Fig 9.5.2 EV-Sales country x sector.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)

    with pd.ExcelWriter(OUT_XLSX) as w:
        sectors.round(4).to_excel(w, sheet_name="Sectors", index=False)
        cells.round(4).to_excel(w, sheet_name="Country x sector", index=False)
    log(f"\nWrote: {OUT_XLSX}; figures in {FIG_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
