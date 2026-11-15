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
