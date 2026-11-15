const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
        TableCell, WidthType, ShadingType, AlignmentType, ImageRun,
        BorderStyle } = require('docx');

const W = 9000;
const grey = "F2F2F2";

const P = (text, opts = {}) => new Paragraph({
  spacing: { after: opts.after ?? 120, line: 276 },
  alignment: opts.align,
  children: [new TextRun({ text, bold: opts.bold, italics: opts.italics,
                           size: opts.size ?? 20, color: opts.color })]
});

const H = (text, level) => new Paragraph({
  heading: level, spacing: { before: 240, after: 120 },
  children: [new TextRun({ text, bold: true, size: level === HeadingLevel.HEADING_1 ? 26 : 22 })]
});

function table(headers, rows, widths) {
  const cell = (t, o = {}) => new TableCell({
    width: { size: o.w, type: WidthType.DXA },
    shading: o.head ? { type: ShadingType.CLEAR, fill: grey } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({
      alignment: o.right ? AlignmentType.RIGHT : AlignmentType.LEFT,
      spacing: { after: 0 },
      children: [new TextRun({ text: String(t), bold: o.head, size: 18 })]
    })]
  });
  return new Table({
    columnWidths: widths,
    width: { size: W, type: WidthType.DXA },
    rows: [
      new TableRow({ tableHeader: true, children: headers.map((h, i) =>
        cell(h, { head: true, w: widths[i], right: i > 0 })) }),
      ...rows.map(r => new TableRow({ children: r.map((c, i) =>
        cell(c, { w: widths[i], right: i > 0 })) }))
    ]
  });
}

const img = (file, w, h) => new Paragraph({
  spacing: { before: 120, after: 60 }, alignment: AlignmentType.CENTER,
  children: [new ImageRun({ type: "png", data: fs.readFileSync(file),
                            transformation: { width: w, height: h } })]
});

const cap = t => new Paragraph({
  spacing: { after: 200 }, alignment: AlignmentType.CENTER,
  children: [new TextRun({ text: t, italics: true, size: 16, color: "595959" })]
});

const doc = new Document({
  styles: { default: { document: { run: { font: "Calibri", size: 20 } } } },
  sections: [{
    properties: { page: { margin: { top: 1000, bottom: 1000, left: 1100, right: 1100 } } },
    children: [

P("Data feasibility test: Yahoo Finance coverage for the FTSE Global All Cap universe",
  { bold: true, size: 28, after: 60 }),
P("Anna Ettikh  ·  22 September 2026  ·  Supervisor: Pavlo Illiashenko",
  { size: 18, color: "595959", after: 240 }),

H("1. What was tested", HeadingLevel.HEADING_1),
P("The universe is the Vanguard Total World Stock ETF (VT) holdings file, as of 31 August 2026, captured on 22 September 2026 from the fund-data endpoint behind the Vanguard product page. Vanguard offers no holdings export, so the file was taken from the payload the page itself loads."),
P("The file lists 10,090 equity positions. It carries no country column, but 99.9% of records carry an ISIN, whose two-letter country prefix is used to derive the Yahoo exchange suffix. Region is then taken from Yahoo's own country field, because an ISIN records legal domicile rather than where a firm operates."),

table(["Universe", "Count", "Share"],
 [["Equity positions in file", "10,090", "100.0%"],
  ["With a ticker", "10,054", "99.6%"],
  ["With an ISIN", "10,090", "100.0%"],
  ["Usable (ticker and ISIN)", "10,054", "99.6%"],
  ["Mapped to a Yahoo symbol candidate", "10,045", "99.9%"],
  ["Distinct ISIN countries", "66", "—"]],
 [4600, 2200, 2200]),
cap("Table 1. The holdings file itself is essentially complete."),

P("Two samples were drawn. Sample A is a simple random draw of 50 holdings, which is representative of the universe by count and therefore gives an unbiased estimate. Sample B allocates 198 holdings equally across region × size terciles, which is not representative but gives usable precision within each region. Yahoo data was pulled on 22 September 2026 using yfinance 1.2.0.", { after: 200 }),

H("2. Headline", HeadingLevel.HEADING_1),
P("Two things have to go right for a firm to enter the sample: its ticker must resolve to a Yahoo symbol, and the fields behind the ratio must be present and usable. Overall coverage is the product of the two."),

table(["Dependent variable", "Usable | resolved (A)", "Usable | resolved (pooled)", "Projected N"],
 [["EV/Sales", "100.0%", "99.1%", "8,650 – 8,675"],
  ["EV/EBITDA", "86.0%", "85.2%", "7,440 – 7,460"],
  ["P/E", "72.1%", "82.9%", "6,230 – 7,260"]],
 [2400, 2200, 2200, 2200]),
cap("Table 2. Symbol resolution is 86.0% in sample A (±9.6pp) and 87.1% pooled (±4.2pp). Projected N applies both bounds to the 10,054 usable holdings."),

P("All three dependent variables are feasible. Even on the most pessimistic reading, the smallest of them retains over six thousand firms, which is ample for a cross-section with country-clustered standard errors."),

H("3. Where coverage breaks", HeadingLevel.HEADING_1),
P("Symbol resolution is the larger of the two losses, and it is concentrated. Japan and North America resolve completely; emerging markets do not."),

table(["Region (ISIN)", "Holdings", "Resolved", "Rate"],
 [["Japan", "42", "42", "100.0%"],
  ["North America", "39", "39", "100.0%"],
  ["Developed Europe", "40", "35", "87.5%"],
  ["Developed Asia-Pacific", "37", "29", "78.4%"],
  ["Emerging", "55", "40", "72.7%"],
  ["Offshore registration", "35", "31", "88.6%"]],
 [3000, 2000, 2000, 2000]),
cap("Table 3. Resolution rate by region. A pilot restricted to US names would have reported 100% and told us nothing."),

img("../output/figures/fig1_field_coverage.png", 520, 312),
cap("Figure 1. Field coverage among resolved firms. EBITDA is the weakest field, as expected."),

img("../output/figures/fig2_dv_by_region.png", 520, 291),
cap("Figure 2. Usable observations by region. Regions with fewer than ten resolved firms are omitted."),

H("4. Two different kinds of loss", HeadingLevel.HEADING_1),
P("Missing data and undefined ratios are separate problems and were measured separately. A firm can be reported perfectly by Yahoo and still drop out because its denominator is negative."),

table(["Dependent variable", "Lost: field missing", "Lost: denominator ≤ 0", "Usable ex-financials"],
 [["EV/Sales", "0.9%", "0.0%", "99.5%"],
  ["EV/EBITDA", "9.7%", "5.1%", "91.1%"],
  ["P/E", "5.1%", "12.0%", "81.2%"]],
 [2400, 2200, 2200, 2200]),
cap("Table 4. Shares of resolved firms, pooled sample."),

P("P/E loses more firms to negative earnings than to missing data. This matters because loss-makers are not randomly distributed: P/E is usable for 95.2% of Japanese firms but only 64.4% of emerging-market firms. Excluding financial firms raises EV/EBITDA usability to 91.1%, which is worth noting given that EV/EBITDA is not a meaningful multiple for banks.", { after: 200 }),

H("5. What this implies for the design", HeadingLevel.HEADING_1),
P("The three-multiple specification survives. EV/Sales is the most robust and is the natural primary dependent variable; EV/EBITDA and P/E are usable but lose materially more firms."),
P("The attrition is not random. It is concentrated in emerging markets and in loss-making firms, which are exactly the observations a study of country-level predictors would least like to lose. This is a limitation to state explicitly rather than a reason to change the design, and it argues for reporting results across all three multiples rather than relying on P/E alone."),
P("A minimum-firms-per-country rule is still needed. The pilot is too small to set the threshold, but the full run will give per-country counts directly."),

H("6. Caveats", HeadingLevel.HEADING_1),
P("The pilot covers 248 of 10,054 holdings, so the confidence intervals are wide — roughly ±4pp pooled and ±10pp on sample A. The unresolved 13% were not inspected individually; they may be recent delistings, markets without a Yahoo suffix in the current map, or securities genuinely absent from Yahoo. Distinguishing those is the obvious next refinement and would raise coverage further. Ratios are currency-neutral, but any size control in levels will need FX conversion, so currency has been captured for every firm."),

H("7. Next steps", HeadingLevel.HEADING_1),
P("The full 10,054-holding pull is feasible — roughly four hours at the current request throttle, and resumable, since every response is cached. Code is on GitHub; this pilot is reproducible end to end from the holdings file."),
P("Two design questions remain open and are not addressed here: the price-timing rule for combining 2025 financials with market prices, and the source for the disclosure and audit-quality indicator."),

    ]
  }]
});

Packer.toBuffer(doc).then(b => { fs.writeFileSync("feasibility_memo.docx", b);
  console.log("wrote feasibility_memo.docx", b.length, "bytes"); });
