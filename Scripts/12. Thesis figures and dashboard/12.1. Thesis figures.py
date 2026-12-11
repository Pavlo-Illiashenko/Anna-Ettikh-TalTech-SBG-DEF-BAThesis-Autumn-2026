"""
12.1. Thesis figures: the figures of the thesis, in print format, every one from
the final winsorised sample (Analysis plan, Deviation 4).

What it does
    Figure 1  Timing: which dates the results, balance sheet, prices and analyst
              targets of a firm with twelve months to June 2026 refer to
    Figure 2  Distribution of the three ratios (log scale)
    Figure 3  EV/Sales by country: raw and sector-reweighted median, and the gap
              to US firms with sector and firm characteristics held equal
    Figure 4  EV/Sales by country and sector, relative to the sector median
    Figure 5  Adjusted country gap against control of corruption
    Widths fit the thesis text column (15.5 cm). Titles and notes are written in
    Word, so the images carry none; they are in the sheet Captions.

Reads:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx  (sheet Sample)
    Output/10. Estimation sample/10.3. Country comparison.xlsx       (sheets Countries,
        Country x sector, Correlations)

Produces:
    Output/12. Thesis figures and dashboard/12.1. Thesis figures/Figure 1.png ... Figure 5.png
    Output/12. Thesis figures and dashboard/12.1. Thesis figures.xlsx  (sheet Captions)
    Output/12. Thesis figures and dashboard/12.1. Thesis figures log.txt

Run from the project folder:  python "Scripts/12. Thesis figures and dashboard/12.1. Thesis figures.py"
"""

import os
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SAMPLE_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
COUNTRY_XLSX = "Output/10. Estimation sample/10.3. Country comparison.xlsx"
OUT_DIR = "Output/12. Thesis figures and dashboard"
FIG_DIR = f"{OUT_DIR}/12.1. Thesis figures"
OUT_XLSX = f"{OUT_DIR}/12.1. Thesis figures.xlsx"
OUT_LOG = f"{OUT_DIR}/12.1. Thesis figures log.txt"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
WIDTH_IN = 15.5 / 2.54
DPI = 300
HEAT_COUNTRIES = 12
INK, INK2, GRID, BLUE, ORANGE = "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6", "#eb6834"
DIVERGING = LinearSegmentedColormap.from_list("bgr", ["#e34948", "#f0efec", "#2a78d6"])
SOURCE = "Source: author's calculations based on Yahoo Finance and World Bank data"
GAP = "gap_pct + sector and firm controls"
SHORT = {"Korea, Rep.": "South Korea", "Hong Kong SAR, China": "Hong Kong", "Turkiye": "Turkey"}
# Figure 5 label offsets in points (dx, dy) where the default would collide
NUDGE = {"USA": (0, 8), "THA": (-5, 1), "TUR": (-5, -1), "IDN": (-5, 0), "AUS": (-5, 0), "SGP": (0, -8), "ITA": (-5, 0),
         "GBR": (-5, 0), "ISR": (-5, 0)}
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


def figure_1():
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 2.35))
    rows = [("Financial results", date(2025, 7, 1), date(2026, 6, 30), BLUE, "twelve months, July 2025 to June 2026"),
            ("Balance sheet", date(2026, 6, 30), None, BLUE, "30 June 2026"),
            ("Share price", date(2026, 7, 1), date(2026, 8, 31), BLUE, "average, July and August 2026"),
            ("Share price, later check", date(2026, 9, 1), date(2026, 10, 26), ORANGE, "average, 1 September to 26 October"),
            ("Analyst price targets", date(2026, 10, 26), None, BLUE, "collected 26 October 2026")]
    for i, (name, a, b, col, text) in enumerate(rows):
        y = len(rows) - 1 - i
        if b is None:
            ax.plot(mdates.date2num(a), y, "o", color=col, markersize=7)
            ax.annotate(text, (mdates.date2num(a), y), xytext=(-8, 0), textcoords="offset points", ha="right",
                        va="center", fontsize=7, color=INK)
        else:
            ax.barh(y, mdates.date2num(b) - mdates.date2num(a), left=mdates.date2num(a), height=0.42, color=col)
            inside = i == 0
            ax.annotate(text, (mdates.date2num(a) + (12 if inside else 0), y), xytext=(0 if inside else -5, 0),
                        textcoords="offset points", ha="left" if inside else "right", va="center", fontsize=7,
                        color="white" if inside else INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=7.5, color=INK)
    ax.set_xlim(mdates.date2num(date(2025, 6, 20)), mdates.date2num(date(2026, 11, 8)))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    style(ax)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 1.png", dpi=DPI)
    plt.close(fig)
    return {"title": "Dates behind one observation: a firm with twelve months ending in June 2026",
            "note": "95% of the firms end in June. For the others every date moves with the end month. The orange bar "
                    "is used only in the check with a later price window."}


def figure_2(s):
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH_IN, 2.2))
    ns = []
    for ax, (r, label) in zip(axes, RATIOS.items()):
        x = s[f"w_{r}"].dropna()
        ax.hist(np.log(x), bins=40, color=BLUE, edgecolor="white", linewidth=0.4)
        ax.axvline(np.log(x.median()), color=INK, linewidth=0.9, linestyle="--")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.12)
        ax.text(np.log(x.median()), ax.get_ylim()[1] * 0.99, f" median {x.median():.1f}", fontsize=6.5, va="top",
                color=INK)
        ticks = [t for t in (0.1, 0.2, 1, 5, 10, 50, 100, 500) if x.min() * 0.75 <= t <= x.max()]
        ticks = [t for t in ticks if t in ((0.2, 1, 5, 50) if r == "ev_sales" else (1, 5, 10, 50, 100, 500))]
        ax.set_xticks(np.log(ticks))
        ax.set_xticklabels([f"{t:g}" for t in ticks])
        ax.set_title(f"{label} ({len(x):,} firms)", fontsize=7.5, loc="left", color=INK)
        style(ax, "y")
        ns.append(f"{label} {len(x)}")
    axes[0].set_ylabel("firms", fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 2.png", dpi=DPI)
    plt.close(fig)
    return {"title": "Distribution of the three multiples in the final sample (log scale), twelve months to mid-2026",
            "note": f"Winsorised at the 1st and 99th percentiles, which gives the small peaks at both ends; the dashed "
                    f"line is the median. Firms with the ratio: {', '.join(ns)}."}


def figure_3(c):
    d = c[c["ratio"] == "EV/Sales"].sort_values(GAP)
    y = np.arange(len(d))
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH_IN, 6.1), sharey=True, gridspec_kw={"width_ratios": [1, 1.05]})
    a.hlines(y, d["raw_median"], d["reweighted_median"], color=GRID, linewidth=2)
    a.plot(d["raw_median"], y, "o", markerfacecolor="white", markeredgecolor=INK2, markersize=4.5, label="raw median")
    a.plot(d["reweighted_median"], y, "o", color=BLUE, markersize=4.5, label="same sector mix")
    a.set_yticks(y)
    a.set_yticklabels([f"{n} ({k})" for n, k in zip(d["name"], d["firms"])], fontsize=6.5, color=INK2)
    a.set_xlim(0, 4.4)
    a.set_title("Median EV/Sales", fontsize=8, loc="left", color=INK)
    a.legend(fontsize=6.5, frameon=False, loc="lower right", handletextpad=0.2)
    us = d["iso3"] == "USA"
    b.hlines(y[~us], d.loc[~us, "gap_ci_low"], d.loc[~us, "gap_ci_high"], color=BLUE, alpha=0.4, linewidth=2)
    b.plot(d.loc[~us, GAP], y[~us], "o", color=BLUE, markersize=4.5)
    b.plot(0, y[us], "D", color=INK, markersize=4.5)
    b.axvline(0, color=INK2, linewidth=0.8)
    b.set_xticks([-60, -40, -20, 0, 20, 40])
    b.set_xticklabels(["\u221260%", "\u221240%", "\u221220%", "0", "+20%", "+40%"])
    b.set_title("Gap to comparable US firms", fontsize=8, loc="left", color=INK)
    for ax in (a, b):
        style(ax)
        ax.tick_params(axis="y", length=0, labelsize=6.5)
        ax.set_ylim(-0.7, len(d) - 0.3)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 3.png", dpi=DPI)
    plt.close(fig)
    return {"title": "EV/Sales by country: medians and the gap to comparable US firms, twelve months to mid-2026",
            "note": "Number of firms in brackets. Left: median of the country's firms, raw and with the sector mix of "
                    "the whole sample. Right: difference to US firms with sector, size, leverage, profitability, "
                    "growth and timing held equal; bars are 95% confidence intervals (robust)."}


def figure_4(cells, s):
    ev = cells[cells["ratio"] == "EV/Sales"]
    top = s[s["ev_sales"].notna()]["name"].value_counts().head(HEAT_COUNTRIES).index
    heat = ev[ev["name"].isin(top)].pivot(index="name", columns="sector", values="relative_to_sector").reindex(top)
    vals = np.log(heat.values.astype(float))
    lim = np.nanmax(np.abs(vals))
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.7))
    im = ax.imshow(vals, cmap=DIVERGING, norm=Normalize(-lim, lim), aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            if not np.isnan(vals[i, j]):
                dark = abs(vals[i, j]) > 0.75 * lim
                ax.text(j, i, f"{heat.values[i, j]:.1f}", ha="center", va="center", fontsize=6.5,
                        color="white" if dark else INK)
    ax.set_xticks(np.arange(-0.5, heat.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, heat.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="both", length=0)
    ax.set_xticks(range(heat.shape[1]))
    ax.set_xticklabels(heat.columns, rotation=35, ha="right", fontsize=7, color=INK2)
    ax.set_yticks(range(heat.shape[0]))
    ax.set_yticklabels(heat.index, fontsize=7, color=INK2)
    for side in ax.spines.values():
        side.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cbt = [t for t in (0.25, 0.5, 1, 2, 4) if abs(np.log(t)) <= lim]
    cb.set_ticks(np.log(cbt))
    cb.set_ticklabels([f"{t:g}" for t in cbt])
    cb.ax.tick_params(labelsize=6.5, colors=INK2)
    cb.outline.set_visible(False)
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 4.png", dpi=DPI)
    plt.close(fig)
    return {"title": "EV/Sales of the same sector in different countries, relative to the sector's median, twelve "
                     "months to mid-2026",
            "note": f"1.0 = the median of that sector in the whole sample; 0.5 = half of it. The {HEAT_COUNTRIES} "
                    "countries with most firms; groups of fewer than 10 firms are left blank."}


def figure_5(c, corr):
    d = c[c["ratio"] == "EV/Sales"].copy()
    r = corr[(corr["ratio"] == "EV/Sales") & (corr["variable"] == "control of corruption")]["r_with_gap"].iloc[0]
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.9))
    ax.axhline(0, color=INK2, linewidth=0.8)
    us = d["iso3"] == "USA"
    ax.plot(d.loc[~us, "corruption_avg5"], d.loc[~us, GAP], "o", color=BLUE, markersize=5.5, markeredgecolor="white",
            markeredgewidth=0.6)
    ax.plot(d.loc[us, "corruption_avg5"], d.loc[us, GAP], "D", color=INK, markersize=5.5)
    for _, row in d.iterrows():
        dx, dy = NUDGE.get(row["iso3"], (5, 0))
        ax.annotate(row["name"], (row["corruption_avg5"], row[GAP]), xytext=(dx, dy), textcoords="offset points",
                    fontsize=6, color=INK2, ha="left" if dx > 0 else "right" if dx < 0 else "center", va="center")
    ax.set_yticks([-60, -40, -20, 0, 20])
    ax.set_yticklabels(["\u221260%", "\u221240%", "\u221220%", "0", "+20%"])
    ax.set_xlim(-1.1, 2.75)
    ax.set_ylim(-68, 18)
    ax.set_ylabel("gap to comparable US firms, EV/Sales", fontsize=7, color=INK2)
    ax.set_xlabel("control of corruption, 2021\u20132025 (higher = less corruption)", fontsize=7, color=INK2)
    style(ax, "y")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/Figure 5.png", dpi=DPI)
    plt.close(fig)
    return {"title": "Gap to comparable US firms and control of corruption, EV/Sales, one dot per country",
            "note": f"Gap from Figure 3 (right). Correlation across the {len(d)} countries, each counted once: {r:.2f}."}


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    s = pd.read_excel(SAMPLE_XLSX, sheet_name="Sample")
    c = pd.read_excel(COUNTRY_XLSX, sheet_name="Countries")
    cells = pd.read_excel(COUNTRY_XLSX, sheet_name="Country x sector")
    corr = pd.read_excel(COUNTRY_XLSX, sheet_name="Correlations")
    for t in (s, c, cells):
        t["name"] = t["country"].replace(SHORT)
    log(f"Final sample: {len(s):,} firms, {s['iso3'].nunique()} countries")
    captions = []
    for k, cap in enumerate([figure_1(), figure_2(s), figure_3(c), figure_4(cells, s), figure_5(c, corr)], 1):
        captions.append({"figure": k, "file": f"12.1. Thesis figures/Figure {k}.png", "title": cap["title"],
                         "note": cap["note"], "source": SOURCE if k > 1 else "Source: compiled by the author"})
        log(f"Figure {k}: {cap['title']}")
    with pd.ExcelWriter(OUT_XLSX) as xl:
        pd.DataFrame(captions).to_excel(xl, sheet_name="Captions", index=False)
    log(f"\nWrote: {OUT_XLSX}; figures in {FIG_DIR}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
