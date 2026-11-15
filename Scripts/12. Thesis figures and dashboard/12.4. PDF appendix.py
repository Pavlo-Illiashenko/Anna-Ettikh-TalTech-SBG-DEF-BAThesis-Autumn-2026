"""
12.4. PDF appendix: the dashboard's views as a static document, so the thesis
does not depend on a web link staying up (meeting of 5 November 2026, 18.4).

What it does
    Assembles an A4 PDF: a cover page, the four thesis figures (12.1), the
    descriptive figures of stage 9 that are not in the main text, and tables of
    country medians and interquartile ranges for each ratio (from the same
    aggregates as the dashboard, 12.2; groups of at least ten firms).

Reads:
    Output/12. Thesis figures and dashboard/12.1. Thesis figures/Figure 1.png ... Figure 4.png
    Output/9. Descriptive statistics/9.4. Countries and regions/Fig 9.4.2 US vs Western Europe.png
    Output/9. Descriptive statistics/9.5. Sectors and country x sector/Fig 9.5.1 Sector medians.png
    Output/9. Descriptive statistics/9.6. Subgroup splits/Fig 9.6.1 Terciles.png
    Output/9. Descriptive statistics/9.6. Subgroup splits/Fig 9.6.2 Variance decomposition.png
    Output/12. Thesis figures and dashboard/12.2. Dashboard aggregates.json

Produces:
    Output/12. Thesis figures and dashboard/12.4. PDF appendix.pdf

Run from the project folder:  python "Scripts/12. Thesis figures and dashboard/12.4. PDF appendix.py"
"""

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
D12 = "Output/12. Thesis figures and dashboard"
D9 = "Output/9. Descriptive statistics"
OUT_PDF = f"{D12}/12.4. PDF appendix.pdf"
AGG = f"{D12}/12.2. Dashboard aggregates.json"
PAGES = [
    (f"{D12}/12.1. Thesis figures/Figure 1.png", "Figure A1. Distribution of valuation ratios (log scale)"),
    (f"{D12}/12.1. Thesis figures/Figure 2.png", "Figure A2. Valuation ratios by country: median and interquartile range"),
    (f"{D12}/12.1. Thesis figures/Figure 3.png", "Figure A3. EV/Sales by country and sector, relative to the sector's global median"),
    (f"{D12}/12.1. Thesis figures/Figure 4.png", "Figure A4. Tests of record: coefficients and 95% confidence intervals"),
    (f"{D9}/9.4. Countries and regions/Fig 9.4.2 US vs Western Europe.png", "Figure A5. US premium over Western Europe, raw and within sector"),
    (f"{D9}/9.5. Sectors and country x sector/Fig 9.5.1 Sector medians.png", "Figure A6. Sector medians"),
    (f"{D9}/9.6. Subgroup splits/Fig 9.6.1 Terciles.png", "Figure A7. Median ratio by tercile of firm characteristics"),
    (f"{D9}/9.6. Subgroup splits/Fig 9.6.2 Variance decomposition.png", "Figure A8. Variance of the log ratio explained by country, sector and firm variables"),
]
A4 = (8.27, 11.69)
SOURCE = "Source: author's calculations based on Yahoo Finance and World Bank data."
INK, INK2 = "#111518", "#4d5660"

# ---------------------------------------------------------------------------


def text_page(pdf, lines):
    fig = plt.figure(figsize=A4)
    y = 0.92
    for size, weight, text in lines:
        fig.text(0.08, y, text, fontsize=size, fontweight=weight, color=INK if weight == "bold" else INK2,
                 va="top", wrap=True)
        y -= 0.02 + size / 400
    pdf.savefig(fig)
    plt.close(fig)


def main():
    with open(AGG, encoding="utf-8") as fh:
        agg = json.load(fh)
    with PdfPages(OUT_PDF) as pdf:
        text_page(pdf, [
            (18, "bold", "Online appendix: valuation multiples by country and sector"),
            (11, "normal", "Anna Ettikh, BA thesis \"Predictors of valuation ratios: evidence from a global sample of listed companies\","),
            (11, "normal", "Tallinn University of Technology, School of Business and Governance, 2026."),
            (10, "normal", agg["period"] + "."),
            (10, "normal", agg["universe"] + "."),
            (10, "normal", agg["sample"] + ". EV/Sales {:,}, EV/EBITDA {:,}, P/E {:,} firms.".format(
                *[agg["ratios"][r]["n"] for r in ("EV/Sales", "EV/EBITDA", "P/E")])),
            (10, "normal", f"Group statistics only; groups with fewer than {agg['min_cell']} firms are not shown."),
            (10, "normal", "The same views are available as an interactive page; this document does not depend on it."),
        ])
        for path, title in PAGES:
            img = mpimg.imread(path)
            h, w = img.shape[:2]
            fig = plt.figure(figsize=A4)
            fig.text(0.06, 0.95, title, fontsize=11, fontweight="bold", color=INK, va="top")
            width = 0.88
            height = min(0.8, width * (h / w) * A4[0] / A4[1])
            ax = fig.add_axes([0.06, 0.92 - height, width, height])
            ax.imshow(img)
            ax.axis("off")
            fig.text(0.06, 0.92 - height - 0.02, SOURCE, fontsize=8, color=INK2, va="top")
            pdf.savefig(fig)
            plt.close(fig)
        for ratio, d in agg["ratios"].items():
            rows = sorted(d["countries"], key=lambda c: -c["median"])
            for start in range(0, len(rows), 45):
                chunk = rows[start:start + 45]
                fig = plt.figure(figsize=A4)
                fig.text(0.06, 0.95, f"Table A{list(agg['ratios']).index(ratio) + 1}. {ratio} by country"
                         + (" (continued)" if start else ""), fontsize=11, fontweight="bold", color=INK, va="top")
                ax = fig.add_axes([0.06, 0.06, 0.88, 0.86])
                ax.axis("off")
                cells = [[c["country"], c["region"], f"{c['n']:,}", f"{c['p25']:.2f}", f"{c['median']:.2f}",
                          f"{c['p75']:.2f}"] for c in chunk]
                t = ax.table(cellText=cells, colLabels=["Country", "Region", "Firms", "25th pct", "Median", "75th pct"],
                             loc="upper left", cellLoc="right", colLoc="right",
                             colWidths=[0.3, 0.28, 0.1, 0.11, 0.1, 0.11])
                t.auto_set_font_size(False)
                t.set_fontsize(7.5)
                t.scale(1, 1.25)
                for (r, cidx), cell in t.get_celld().items():
                    cell.set_edgecolor("#dfe4e9")
                    if cidx in (0, 1):
                        cell.set_text_props(ha="left")
                fig.text(0.06, 0.03, SOURCE, fontsize=8, color=INK2)
                pdf.savefig(fig)
                plt.close(fig)
    print(f"Wrote: {OUT_PDF}")


if __name__ == "__main__":
    main()
