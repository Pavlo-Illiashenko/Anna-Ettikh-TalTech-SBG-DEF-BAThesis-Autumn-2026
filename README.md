# Thesis feasibility pilot — Yahoo Finance coverage for a global all-cap sample

Code for the data-feasibility test behind the BA thesis *"Predictors of valuation
ratios: evidence from a global sample of listed companies"* (TalTech, supervisor
Pavlo Illiashenko).

## What this answers

Whether the three intended dependent variables — **EV/Sales, EV/EBITDA, P/E** —
can actually be constructed from Yahoo Finance for the FTSE Global All Cap
universe (proxied by the Vanguard VT ETF holdings file), and how much of the
sample is lost, where, and why.

## Setup

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

Put the VT holdings file at `data/vt_holdings.csv`, or set `SHARED` in
`config.py` to your local copy of the shared OneDrive folder and place the file
in its `Input/` folder. Nothing else needs changing.

## Run

```bash
./.venv/bin/python 01_load_holdings.py   # parse + normalise the holdings file
./.venv/bin/python 02_build_symbols.py   # local ticker -> Yahoo symbol candidates
./.venv/bin/python 03_sample.py          # draw the two pilot samples
./.venv/bin/python 04_pull_yahoo.py      # fetch fields (cached, throttled)
./.venv/bin/python 05_coverage.py        # tables + figures
```

Results land in `output/` (gitignored). Raw Yahoo responses are cached per
symbol in `cache/`, so reruns are free and a throttled run can be resumed.

## Design notes

**Ticker mapping is the main risk.** Holdings files carry local exchange tickers
(Toyota is `7203`, not `7203.T`). A naive pull resolves US names and silently
fails elsewhere, producing a coverage figure that describes a US sample rather
than a global one. `markets.py` maps country → Yahoo suffix and returns *several*
candidates where a market is ambiguous (China `.SS`/`.SZ`, Korea `.KS`/`.KQ`,
India `.NS`/`.BO`, Canada `.TO`/`.V`). Step 4 tries them in order and records
which one resolved, so the guesswork is visible rather than hidden.

**Two samples.** A simple random draw is dominated by US large caps and
overstates coverage, so the pilot also draws a sample stratified by region ×
size tercile (position market value proxies market cap in a cap-weighted index).
Both are reported; the gap between them is itself a finding.

**Usable ≠ present.** A ratio needs both fields *and* a positive denominator.
Negative EBITDA and negative EPS remove firms that Yahoo reports perfectly well,
so coverage and usability are reported separately.

Ratios are currency-neutral (numerator and denominator share a currency), but
any size control in levels would need FX conversion — `currency` is captured
for that reason.
