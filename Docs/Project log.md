# Project log

What changed, why, and in what order. Short dated entries, newest at the bottom.
Status and next steps live in `~/Thesis/ACTION_PLAN.md`; the reasoning behind each
descriptive chart lives in `Docs/Insight log.md`.

---

**5 Nov 2026 · Supervisor meeting.** The design moves to Pavlo's TTM pipeline (shared
folder, stages 1–8). Priority: descriptive analysis before regressions. Action plan
written (`~/Thesis/ACTION_PLAN.md`). Literature note on negative multiples added to
`~/Thesis/reference/literature/READING_NOTES.md`.

**7 Nov · Environment.** Pavlo's 30 scripts parse on Anna's Python 3.9.6 `.venv`
(no 3.10-only syntax; every import installed), so no new Python. Pre-defence
confirmed for **27 Nov**.

**15 Nov · Stage 8 received; old pipeline archived.** The stage-8 outputs and two
Docs files were copied in. On macOS `Output/` and the old `output/` are the same
folder, so the old annual outputs (40 files) moved to `Output/0. Archive/` and the
folder was renamed `Output`. The old `cache*` folders and scripts are untouched.
**Not yet here:** `Scripts/1–8` and `Input/` (the 7 Nov copies were lost from
Downloads), and the stage 1–7 outputs (sent 15 Nov but gone from Downloads before
they could be copied).

**15 Nov · Stage 9 built.** Scripts 9.1–9.8 in `Scripts/9. Descriptive statistics/`,
one judgment table `Input/9. Descriptive statistics/Regions.xlsx`, outputs in
`Output/9. Descriptive statistics/`.
- 9.1 reproduces 8,418 firms and 5,713 with all three ratios.
- Tier 3 (provisional model-eligible): EV/Sales 5,543, EV/EBITDA 5,160, P/E 5,603.
- Main data finding: **India loses 521 of 561 firms** to the same-date balance-sheet
  rule (half-yearly reporting). This is for Pavlo.
- Rerun from an empty `Output/9` gives identical workbooks.

Findings pack: `Docs/Findings for supervisor - descriptive statistics.docx`, built
by `~/Thesis/tools/build_findings_pack.js`.

**16 Nov · Restructure finished (C1, C5); audit (C3, partial).** Old FY2025 scripts and
`mapping/` moved to `Scripts/0. Archive/`, old docs to `Docs/Anna's documents/`, the
pre-registration to `Docs/ANALYSIS_PLAN.md` (git history kept), caches and `data/` to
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

**16 Nov · Deviation 3 committed before estimation (`3ce7116`).** `Docs/ANALYSIS_PLAN.md`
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
- **Dashboard page**, published privately at
  https://claude.ai/artifact/HfVT65Q92Fmkkg9eXBSzqX. Sharing is Anna's decision.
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
- **Checks** (`~/Thesis/tools/check_draft.py`): every citation is in the reference
  list and vice versa (37 entries, 28 journal articles); 2 causal-word hits, both
  non-causal; no section starts or ends with a table or figure.
- **Electronic appendix** rebuilt from the stage-11 raw output (294 extracts).
- **Other deliverables:**
  - slides (9, with speaker notes): https://claude.ai/artifact/Jgn7vkLKSv4SXPFqgpE76i
  - `Docs/Defence Q&A.md`
  - the findings pack, extended with preliminary results
  - the email draft, rewritten
  - the HANDOFF current-state box
  - the pipeline overview, extended with stages 10–12
