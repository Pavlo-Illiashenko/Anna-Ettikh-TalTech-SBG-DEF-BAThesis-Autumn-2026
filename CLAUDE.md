# Anna Ettikh — BA thesis data pipeline

*Predictors of valuation ratios: evidence from a global sample of listed companies*
(TalTech SBG, autumn 2026; supervisor Pavlo Illiashenko). Read this first.

## Layout — four folders, one job each, same numbering in all of them
| Folder | Holds | In git? |
|---|---|---|
| `Input/N. Stage/` | judgment calls as Excel tables, each with a reason | no (OneDrive) |
| `Scripts/N. Stage/N.k. Name.py` | one standalone script per step | **yes** |
| `Output/N. Stage/` | everything scripts write: Excel + `… log.txt`, figures | no (OneDrive) |
| `Docs/` | central documents (below) | yes (`.md`) |

Stages: 1 Tickers · 2 Financials TTM · 3 Annual 2025 (unused) · 4 Prices · 5 Analysts and
ownership · 6 Country-level data · 7 Country and FX · 8 TTM sample (stages 1–8 by Pavlo) ·
**9 Descriptive statistics · 10 Estimation sample · 11 Regressions · 12 Thesis figures and
dashboard**. `Scripts/0. Archive` and `Output/0. Archive` hold Anna's earlier FY2025
pipeline: reference only, not run.

## Rules for every script
- Header docstring: what it does and why, `Reads:`, `Produces:`, how to run it.
- A configuration block with every path and setting written out; **relative paths**,
  run from the project folder: `.venv/bin/python "Scripts/9. …/9.1. Firm table.py"`.
- **No shared config, no imports between scripts**; steps talk only through files.
  Some duplication is accepted for readability.
- Excel output with a Summary sheet and a log file. Nothing dropped silently: flags first,
  exclusions only in stage 10, each counted in the sample-flow ledger.
- Python 3.9 (`.venv`, `requirements.txt`). Run with `-W error::FutureWarning`.

## The pipeline is linear
Change something at the step where it arises (or in its Input table), rerun that step,
then **every later step in order**. Never patch an output by hand. Stage 9 onward reruns
in seconds; a full rerun from an empty `Output/9…12` must give identical workbooks.

## Analysis integrity
`Docs/ANALYSIS_PLAN.md` is the pre-registration (specifications, signs, readings). It is
never edited above its Deviations section; changes are appended as deviations **before**
the affected results are run. Language: "is associated with", never causal.

## Where things are synced
- **Code → GitHub**: Pavlo's repo (`origin`), branch `ttm-pipeline`. Push only when Anna
  says so. Never commit `Input/`, `Output/` or licensed data.
- **Data and documents → OneDrive** shared folder (manual upload; staged in `to_upload/`).
- Downloads on this Mac gets cleared: save incoming files to `_incoming/` instead.

## Central documents (keep few; update in place, no dated copies)
- `Docs/Pipeline overview.md` — what each stage does and why (Pavlo's, extended).
- `Docs/Variable definitions - TTM sample.xlsx` — every variable and flag.
- `Docs/Project log.md` — what changed, why, when.
- `Docs/Insight log.md` — one entry per descriptive chart: finding → next question.
- `Docs/ANALYSIS_PLAN.md`, `Docs/Variable rationale.xlsx`, `Docs/Defence Q&A.md`.
- Status and next steps: `~/Thesis/ACTION_PLAN.md`; private handover: `HANDOFF.md`.
