# Project log

What changed, why, and in what order. Short dated entries, newest at the bottom.
Status and next steps are kept in Anna's action plan. The reasoning behind each
descriptive chart is in the section *Descriptive findings (stage 9)* at the end.

---

**5 Nov 2026 · Supervisor meeting.** The design moves to Pavlo's TTM pipeline (shared
folder, stages 1–8). Priority: descriptive analysis before regressions. Action plan
written. Literature note on the treatment of negative multiples written (Liu, Nissim &
Thomas 2002; Bhojraj & Lee 2002; Lee & Ng 2009).

**7 Nov · Environment.** Pavlo's 30 scripts parse on Anna's Python 3.9.6 `.venv`
(no 3.10-only syntax; every import installed), so no new Python. Pre-defence
confirmed for **27 Nov**.

**15 Nov · Stage 8 received; old pipeline archived.** The stage-8 outputs and two
Docs files were copied in. On macOS `Output/` and the old `output/` are the same
folder, so the old annual outputs (40 files) moved to `Output/0. Archive/` and the
folder was renamed `Output`. The old `cache*` folders and scripts are untouched.
**Not yet here:** `Scripts/1–8`, `Input/1–8` and the stage 1–7 outputs.

**15 Nov · Stage 9 built.** Scripts 9.1–9.8 in `Scripts/9. Descriptive statistics/`,
one judgment table `Input/9. Descriptive statistics/Regions.xlsx`, outputs in
`Output/9. Descriptive statistics/`.
- 9.1 reproduces 8,418 firms and 5,713 with all three ratios.
- Tier 3 (provisional model-eligible): EV/Sales 5,543, EV/EBITDA 5,160, P/E 5,603.
- Main data finding: **India loses 521 of 561 firms** to the same-date balance-sheet
  rule (half-yearly reporting). This is for Pavlo.
- Rerun from an empty `Output/9` gives identical workbooks.

Findings pack: `Docs/Anna's documents/Findings for supervisor.docx`.

**16 Nov · Restructure finished (C1, C5); audit (C3, partial).** Old FY2025 scripts and
`mapping/` moved to `Scripts/0. Archive/`, old docs to `Docs/Anna's documents/`, the
pre-registration to `Docs/Anna's documents/Analysis plan.md` (git history kept), caches and `data/` to
`Output/0. Archive/`. New `.gitignore` keeps `Input/`, `Output/` and all data out of git.
`CLAUDE.md` written. Audit: Pavlo's `Scripts/1–8` and `Input/` are not on this Mac, so
only the stage-8 logs could be audited: every step reads 8,418 firms and the counts chain
(7,546 share counts → 7,511 market caps → 7,479 EV/Sales; 38 Input fixes = 35 + 3
applied). Script-level audit (headers, relative paths, imports) to do when the scripts
arrive.

**16 Nov · Decisions on the numbers (C16-C18).** 9.9 verifies the FX identities of
8.5/8.6 exactly (market cap = price × shares × window-average cross rate; 743 firms with a
ratio have a price currency different from the statement currency, mostly mainland
Chinese firms listed in Hong Kong). Negative-multiple convention closed on Liu, Nissim &
Thomas (2002), Bhojraj & Lee (2002) and Lee & Ng (2009) (`READING_NOTES.md`). Sample rules
written to `Input/10. Estimation sample/Sample rules.xlsx`: **provisional until Pavlo
confirms on 17 Nov**.

**16 Nov · Deviation 3 committed before estimation (`3ce7116`).** `Docs/Anna's documents/Analysis plan.md`
records the TTM variable mapping, timing dummies, cluster counts and robustness changes
(check 4 replaced by its closest proxy, because stage 8 has no ISIN country).

**16 Nov · Stages 10-11.** Samples: EV/Sales 5,413 firms / 31 countries; EV/EBITDA
5,030 / 31; P/E 5,468 / 33. The ledger reconciles each to 8,418.
- **Tests of record:** same readings as the FY2025 design on all nine tests. H1 and
  H2a are not supported (negative, wild bootstrap p 0.14–0.70); H2b is inconclusive.
- **Robustness:** H1 is not stable in sign. It is negative and borderline with
  last-value macro variables (bootstrap p 0.06–0.09), positive in the multilevel model
  and without the US. 5 of 153 slices have bootstrap p < 0.05, about chance (7.7).
- **Conditional tests:** C2 (corruption × analysts) is positive for all three ratios
  (bootstrap p ≤ 0.002) and C3 for EV/Sales and P/E. Both replicate the FY2025 results.
- **Entropy balancing** balances exactly. Firms in cleaner countries have 18–25% lower
  multiples than comparable firms elsewhere (EV/EBITDA p 0.04; others not significant);
  illustrative only.

**16 Nov · Stage 12.**
- **Thesis figures** 1–4, without embedded titles (SGB).
- **Dashboard aggregates** with an automated disclosure test (n ≥ 10, no firm fields or
  identifiers).
- **Dashboard page**, published privately as a web page; sharing is Anna's decision.
- **PDF appendix**, 12 pages.

Yahoo's terms (read 16 Nov,
legal.yahoo.com/us/en/yahoo/terms/otos) forbid:
- automated data collection without permission;
- reproducing, distributing or creating derivative works of their content without
  written permission;
- any "aggregated data source" that competes with or substitutes for Yahoo's services.

The dashboard shows only country/sector medians and counts, which are not a substitute
for Yahoo's data. But the terms do not explicitly permit publishing them. Recommendation:
share the link with the supervisor and committee rather than publicly. Also state the
automated collection as a data limitation in Ch. 2. Not legal advice.

**16 Nov · Thesis text and handover (C26-C36).**
- **Draft v03** is rewritten on the TTM basis; Chapter 1 is unchanged.
  `build_draft.py` is retargeted to stages 10–12 and builds 15 tables and 4 figures,
  11,592 words incl. tables.
- **Checks** (pre-submission script): every citation is in the reference
  list and vice versa (37 entries, 28 journal articles); 2 causal-word hits, both
  non-causal; no section starts or ends with a table or figure.
- **Electronic appendix** rebuilt from the stage-11 raw output (294 extracts).
- **Other deliverables:**
  - pre-defence slides (9, with speaker notes)
  - a defence Q&A sheet
  - the findings pack, extended with preliminary results
  - the pipeline overview, extended with stages 10–12

**16 Nov · Files organised like the shared folder.**
- **This folder is now an exact mirror of the shared folder:** `Input/ Scripts/
  Output/ Docs/` plus `CLAUDE.md`, and it is the OneDrive upload set (`to_upload/` is
  gone).
- **Output names follow the step names:**
  - `10.2. Winsorise and transform.xlsx`, one workbook (it was two);
  - `12.1. Thesis figures/Figure n.png`;
  - `12.3. Dashboard page.html`;
  - `12.4. PDF appendix.pdf`.

  A rerun from empty folders gave identical data (51 sheets).
- **`Docs/`** = Pipeline overview, Variable definitions, this log (the Insight log is
  merged in as its last section).
- **Thesis documents** are in `Docs/Anna's documents/`:
  - `Ettikh_draft.docx` (= v03) and `Ettikh_electronic_appendix.docx`;
  - `Analysis plan.md` (the pre-registration, formerly `ANALYSIS_PLAN.md`);
  - `Variable rationale.xlsx`, `Findings for supervisor.docx`, `Defence Q&A.md`;
  - `0. Archive FY2025/` (old README, sample definition, feasibility memo,
    problem/hypotheses note).
- **Private planning notes** left this folder. The October upload set and cache tarball
  are in `Output/0. Archive/FY2025 upload set/`.
- **GitHub** holds the code and its documentation only; the Word and Excel documents,
  the defence Q&A and the problem/hypotheses note travel via OneDrive.

**16 Nov · Stage 1–8 scripts and inputs received; audit done (C3).** Pavlo's 28 scripts
(`Scripts/1–8`) and the Input tables (`Input/0–2, 6–8`) are now in the project, and the
stage 1 and 7 outputs too. Audit against the conventions of the Pipeline overview: every
script opens with a full description (186–658 words) and names what it reads and
produces; none uses an absolute path or imports another script; every library they import
is in `requirements.txt`. Pavlo's copy of `Scripts/0. Archive` matches ours apart from
Windows line endings and today's relative-path fix in `config.py`.

**23 Nov · Supervisor feedback on the 16 Nov draft and findings pack.** No pipeline change
yet; the draft text was revised the same day. Changes requested for the analysis:
- **One final sample** for all three ratios: financial firms and REITs excluded from P/E
  too; a firm stays in when one ratio is NA; winsorise on that sample. Every table and
  figure comes from it (the figures still use the raw sample).
- **Cross-country comparison:** sector-reweighted medians for every country, with the
  sector mix of the whole final sample as the reference; and the regression of stage 9.6
  (country and sector dummies plus size, leverage, ROA, growth) on the final sample, with
  the United States as the omitted country, reporting exp(b) − 1 with country-clustered
  confidence intervals. One table puts raw median, reweighted median and adjusted gap side
  by side; one figure plots the adjusted gap against control of corruption.
- **H1:** control of corruption residualised on ln GDP per capita, in place of corruption
  in M3 and M4.
- **Economic significance** per one standard deviation, exp(b · SD) − 1.

These are changes after results exist, so they go into the Analysis plan as a deviation
before they are run.

**11 Dec · One final sample, country comparison, pre-defence checks (Deviation 4).** Answers
the supervisor's feedback of 23 Nov (P1–P7) and the pre-defence of 27 Nov.
- **Sample:** one sample for all ratios, financial firms and REITs out of P/E too: 5,440 firms,
  31 countries. EV/Sales and EV/EBITDA keep their firms; P/E 5,468 → 4,555. All nine readings
  unchanged.
- **10.3 Country comparison:** firms in 27 of 30 countries below comparable US firms on EV/Sales,
  median gap −34%, Japan −63%. The spread of country effects hardly shrinks (0.34 → 0.31 → 0.30).
  Clustered errors are about half the robust ones for country dummies, so robust ones are used.
- **11.6, later prices (1 Sep–26 Oct):** 5,137 firms; the new download reproduces the saved
  July–August averages for 5,132 of 5,141 firms within 2%. Nothing changes.
- **11.6, latest balance sheet:** 6,092 firms, India 21 → 468. H1 and H2b unchanged; the
  disclosure coefficient becomes significantly negative for EV/Sales and P/E, because of India.
- **Found while checking:** in M3 ln GDP per capita is significant only in the ordinary test.
  Income alone and corruption alone each pass the strict test; together neither does. The text
  now says this. The old draft's "24.6% of the sample" for the four countries with Doing
  Business irregularities was wrong: it is 34.3% (China alone 32.8%).
- **Not rebuilt:** 12.2–12.4 (dashboard, PDF appendix) still show the November sample. They are
  not part of the thesis.
- Committed locally on branch `ttm-pipeline`; not pushed.

**11 Dec · Country differences become the first research question (Deviation 5).** Step 10.3 now also
reports how much of the country part of R-squared the five variables of M4 reach: 70 / 63 / 62% for
EV/Sales / EV/EBITDA / P/E. Weighted by firms the spread of the gaps halves (0.33 → 0.17); counting
each country once it does not shrink. No earlier number changed.

**16 Dec · Online appendix on GitHub; branch merged into `main`.** At the supervisor's request the raw
output of all 77 reported models is published as `Docs/Ettikh_online_appendix.md` (aggregates only, so
the Yahoo Finance terms are respected) and linked from Section 2.4 and the list of references, together
with the repository. The thesis now states one significance rule: for the hypotheses and the country
variables the p-value from the wild cluster bootstrap decides (below 0.05 significant, below 0.10 weakly
significant); H1 is reported as rejected. No script or number changed.

---

## Descriptive findings (stage 9)

One entry per chart or table: what it shows and the next question it raises (merged here
from the former Insight log on 16 Nov 2026). Numbers are reproduced by rerunning 9.1–9.9.

**15 Nov 2026 · 9.1 Firm table.** Stage 8 joins cleanly: 8,418 firms, 5,713 with
all three ratios, both exactly as in the Pipeline overview. Tier 3: EV/Sales 5,543,
EV/EBITDA 5,160, P/E 5,603. **Taiwan's 501 EV/Sales firms are all outside tier 3**,
because they have no World Bank macro data.
*Next:* decide whether Taiwan enters the models without macro controls (robustness)
or not at all.

**15 Nov · 9.2 Coverage and signs.** **India loses 521 of 561 firms** because there is
no balance sheet dated at the end of the twelve months; Indian firms publish balance
sheets half-yearly (March, September). No other country comes close: the UK loses 27%,
Ireland 24%, Australia 15%, the US 5%. Loss-makers: 1,117 firms have net income ≤ 0
(no P/E) and 494 have EBITDA ≤ 0 (no EV/EBITDA). There are 184 negative EV/Sales
values, all from a negative EV, and 48 negative EV/EBITDA values.
*Next:* ask Pavlo whether half-yearly reporters may use the latest balance sheet
before the end of the twelve months (March 2026). This is a question for him,
because it changes step 8.4–8.6.

**15 Nov · 9.3 Distributions.** All three ratios are heavily right-skewed in levels
(skew 47–69) and close to symmetric in logs (skew 0.4–1.3). Tier-3 medians are
EV/Sales 2.1x, EV/EBITDA 11.2x and P/E 18.4x.
*Next:* log ratios as dependent variables; outlier treatment is then a second-order
choice (see 9.7).

**15 Nov · 9.4 Countries and regions.** Country medians spread by a factor of about
4 on EV/Sales: Japan 1.05x and Korea 1.2x at the bottom, India 4.0x (21 firms),
Israel 3.9x and Canada 3.1x at the top. The **US premium over Western Europe is not
sector mix**:

| | raw gap | within-sector gap |
|---|---|---|
| EV/Sales | +56% | +53% |
| EV/EBITDA | +45% | +63% |
| P/E | +28% | +27% |

All within-sector gaps have p < 0.001 (HC1).
*Next:* see whether the US gap survives firm characteristics (growth, size, ROA).
That is the regression stage, not this one.

**15 Nov · 9.5 Sectors and country × sector.** Sector medians differ by a factor of
3–4. On EV/Sales the order is real estate (non-REIT) 4.5x, technology 3.9x and
utilities 3.7x at the top, consumer cyclical 1.2x at the bottom. In the heat-map,
**Japan and Korea sit below the global sector median in almost every sector**
(0.4–0.7x). The low country medians are therefore not a sector-composition effect.
Canada's basic materials sit at 2.4x the global sector median.
*Next:* the country effect within sector is the descriptive counterpart of H1/H2:
does it line up with corruption and disclosure?

**15 Nov · 9.6 Subgroup splits.** Country fixed effects alone explain 8–10% of the
variance of the log ratio, sector alone 11–12%, both together 18–19%. Adding five
firm variables (size, ROA, growth, volatility, leverage) brings this to 29–35%.
**Most variation is within country-sector cells.** By tercile, higher growth and
higher volatility go with higher multiples (P/E: 15.5x in the low-volatility
tercile vs 27.8x in the high one), and larger firms with lower ones. ROA is
U-shaped for EV ratios.
*Next:* the volatility pattern runs against the discount-rate story. It is
probably growth firms being riskier, and needs the multivariate model.

**15 Nov · 9.7 Data-quality sensitivity.** The price-window flags touch very few
firms: 55 stale windows (43 with EV/Sales), 40 without an FX rate, 2 with too few
days, 0 with a jump. In logs, the outlier treatment barely matters: mean log
EV/Sales is 0.765 with no treatment and 0.751 after trimming 3/97. In levels it
matters a lot: the mean goes from 15.8 to 3.3.
*Next:* winsorise 1/99 as the main choice, trim 1/99 and 3/97 as robustness.

**15 Nov · 9.8 Correlations and VIF.** Corruption (5-year average) vs ln GDP per
capita correlates at 0.86 (52 countries). This is the same collinearity as in the
annual design (0.859). VIFs are 5.6 for corruption and 4.8 for GDP with 5-year
averages, and 4.3 / 4.3 with last values. Corruption vs disclosure is −0.13 across
countries. Last values and 5-year averages correlate at 0.996–0.998, so the window
choice is nearly immaterial for levels.
*Next:* report corruption with and without GDP per capita (as pre-registered).
