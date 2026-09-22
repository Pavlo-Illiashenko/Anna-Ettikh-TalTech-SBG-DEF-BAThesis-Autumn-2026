# Thesis feasibility pilot — Yahoo Finance coverage for a global all-cap sample

Code for the data-feasibility test behind the BA thesis *"Predictors of valuation
ratios: evidence from a global sample of listed companies"* (TalTech, supervisor
Pavlo Illiashenko).

## What this answers

Whether the three intended dependent variables — **EV/Sales, EV/EBITDA, P/E** —
can be constructed from Yahoo Finance for the FTSE Global All Cap universe
(proxied by the Vanguard VT ETF holdings file), and how much of the sample is
lost, where, and why.

## Getting the holdings file

**This step cannot be automated.** Vanguard publishes no holdings export, and the
product page sits behind bot protection that blocks scripted access. The file is
obtained by hand:

1. Open `https://investor.vanguard.com/investment-products/etfs/profile/vt` in a
   normal browser and go to **Portfolio composition → Holding details → Equity**.
   (Not *Portfolio composition file* — that tab is the daily creation basket, a
   representative sample, not the fund's holdings.)
2. Open DevTools → **Network** → **Fetch/XHR**, tick **Preserve log**, reload.
3. Select the **`VT-AdditionalFundData`** request → right-click → **Copy response**.
4. Save it as `data/vt_holdings.json`.

Record the `holdingDetails.asOfDate` value and the row count; step 1 writes both
to `output/holdings_asof.txt`. The payload also carries `historicalPrice` and
`premiumDiscountDetails`, which this pipeline ignores.

As captured on 2026-09-22: **10,090 equity positions, as of 2026-08-31**.

## Setup

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

Leave `SHARED = None` in `config.py` to read from `data/`, or set it to the local
path of the shared OneDrive folder to read from its `Input/` directory instead.
That is the only line either of us needs to change.

## Run

```bash
./.venv/bin/python 01_load_holdings.py   # parse + normalise the holdings file
./.venv/bin/python 02_build_symbols.py   # ticker + ISIN -> Yahoo symbol candidates
./.venv/bin/python 03_sample.py          # draw the two pilot samples
./.venv/bin/python 04_pull_yahoo.py      # fetch fields (cached, throttled)
./.venv/bin/python 05_coverage.py        # tables + figures
./.venv/bin/python 06_publish.py         # stamp provenance, copy to OneDrive
```

Results land in `output/` (gitignored). Raw Yahoo responses are cached per symbol
in `cache/`, so reruns are free and a throttled run can be resumed. The full
~10,000-holding pull takes roughly four hours at the current request pause.

## Design notes

**Ticker mapping is the main risk.** The holdings file carries local exchange
tickers (Toyota is `7203`, not `7203.T`) and **no country column**. A naive pull
resolves US names and silently fails elsewhere, producing a coverage figure that
describes a US sample rather than a global one.

99.9% of records carry an **ISIN**, whose two-letter prefix gives the country of
registration; `markets.py` maps that to a Yahoo exchange suffix. Where a market
is ambiguous (China `.SS`/`.SZ`, Korea `.KS`/`.KQ`, India `.NS`/`.BO`, Canada
`.TO`/`.V`) it returns several candidates, tried in order, and step 4 records
which one resolved. Offshore registrations (Cayman, Bermuda) are legal domiciles
rather than markets, so those fall back to ticker shape — numeric tickers are
treated as Hong Kong.

Region is taken from **Yahoo's own `country` field** after resolution, not from
the ISIN, because an ISIN records where a firm is registered rather than where it
operates.

**Two samples.** A simple random draw of 50 is representative of the universe by
count and gives an unbiased estimate with wide confidence intervals. A stratified
draw of ~200 allocates equally across region × size tercile, which is *not*
representative but gives usable precision within each region. Both are reported;
the gap between them is itself a finding. Position market value proxies market
cap for the size strata, since the index is cap-weighted.

**Usable ≠ present.** A ratio needs both fields *and* a positive denominator.
Negative EBITDA and negative EPS remove firms that Yahoo reports perfectly well,
so coverage and usability are reported separately.

Ratios are currency-neutral (numerator and denominator share a currency), but any
size control in levels would need FX conversion — `currency` is captured for that
reason.
