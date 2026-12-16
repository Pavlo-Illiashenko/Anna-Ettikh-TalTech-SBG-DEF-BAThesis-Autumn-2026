# Predictors of valuation ratios: evidence from a global sample of listed companies

BA thesis of Anna Ettikh, TalTech School of Business and Governance, autumn 2026.
Supervisor: Pavlo Illiashenko, PhD.

The thesis asks what explains differences in valuation multiples (EV/Sales, EV/EBITDA,
P/E) between firms and between countries, and whether the quality of a country's
information environment (control of corruption, disclosure rules) and of the firm's own
(analyst disagreement) is associated with them. The sample is the Vanguard Total World
Stock ETF (FTSE Global All Cap) on 31 August 2026: 8,418 firms with trailing-twelve-month
results to mid-2026, 5,000–5,500 in the estimation samples, 31–33 countries.

## What is in this repository, and what is not

| Here (GitHub) | Shared OneDrive folder only |
|---|---|
| `Scripts/`: every script, one per step | `Input/`: judgment tables (Excel) |
| `Docs/*.md`: pipeline overview, project log | `Output/`: all downloads and results |
| `Docs/Ettikh_online_appendix.md`: the thesis's online appendix (raw model output) | |
| `Docs/Anna's documents/Analysis plan.md`: the pre-registration | Thesis documents: draft, findings, variable definitions, defence Q&A |

Data and Office files are not committed: the raw downloads are licensed (Yahoo Finance,
World Bank), and documents travel through the shared folder. Folder and file names are the
same in both places, so a script's `Reads:` / `Produces:` paths work in either.

## Structure

Four folders, one job each, numbered by step (Step 4.1 is
`Scripts/4. Download prices/4.1. Daily prices.py`, writes to `Output/4. Download prices/`,
and reads its judgment calls, if any, from `Input/4. Download prices/`):

| Stage | Steps | Built by |
|---|---|---|
| 1. Tickers | holdings → one Yahoo listing per firm (9,881 firms) | Pavlo |
| 2. Download financials TTM | twelve-month statements; one period per firm (8,418 firms) | Pavlo |
| 3. Download financials 2025 | annual statements (downloaded, not used) | Pavlo |
| 4. Download prices | daily prices since 2016 | Pavlo |
| 5. Firm-level information | analysts, ownership, governance | Pavlo |
| 6. Country-level data | World Bank macro, governance, Doing Business | Pavlo |
| 7. Country and FX | country per firm, daily exchange rates | Pavlo |
| 8. TTM sample | share-count audit, prices, ratios and all variables per firm | Pavlo |
| 9. Descriptive statistics | firm table, coverage, distributions, countries, sectors, splits, sensitivity, correlations, FX check | Anna |
| 10. Estimation sample | sample rules with a sample-flow ledger; winsorising and logs | Anna |
| 11. Regressions | pre-registered baseline with a wild cluster bootstrap, robustness, conditional tests, entropy balancing | Anna |
| 12. Thesis figures and dashboard | thesis figures, aggregates-only dashboard, PDF appendix | Anna |

`Scripts/0. Archive/` keeps Anna's earlier fiscal-year pipeline for reference; it is not
part of this pipeline.

## Documents

- [`Docs/Pipeline overview.md`](Docs/Pipeline%20overview.md): what every step does and why. Read first.
- [`Docs/Project log.md`](Docs/Project%20log.md): what changed, why and when, plus the descriptive findings.
- [`Docs/Anna's documents/Analysis plan.md`](Docs/Anna's%20documents/Analysis%20plan.md): the pre-registration (hypotheses, models, reading rules, dated deviations).
- [`Docs/Ettikh_online_appendix.md`](Docs/Ettikh_online_appendix.md): the online appendix of the thesis, unedited output of every reported model.
- [`CLAUDE.md`](CLAUDE.md): working rules for the project.

## Running it

Python 3.9+, packages in `requirements.txt`. Run each script from the project folder, in
step order; the pipeline is linear, so after a change rerun that step and every later one:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python "Scripts/9. Descriptive statistics/9.1. Firm table.py"
```

Stages 9–12 need the stage-8 outputs from the shared folder and rerun in under two
minutes; a rerun from empty output folders reproduces every workbook exactly.
