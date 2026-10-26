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
./.venv/bin/python 15_pull_annual.py     # FY2025 statements + Q1 2026 prices
./.venv/bin/python 05_coverage.py        # tables + figures
./.venv/bin/python 06_publish.py         # stamp provenance, copy to OneDrive
```

## Which financials: `config.BASIS`

The dependent variables can be built on two bases, and every script follows
`BASIS` in `config.py`:

| `BASIS` | Financials | Price | Source |
|---|---|---|---|
| `"annual"` (default) | FY2025 annual statements: each firm's latest fiscal year ending in calendar 2025 | mean daily close, Q1 2026 | `15_pull_annual.py` |
| `"ttm"` | trailing twelve months to June 2026 | 22 Sept 2026, the pull date | `04_pull_yahoo.py` |

`annual` is the design as specified (2025 annuals, Q1 2026 price, no look-ahead).
`ttm` is what Yahoo's summary endpoint returns and is kept for comparison.
Scripts never read raw Yahoo fields for the ratios; they read `dv_ev`, `dv_sales`,
`dv_ebitda`, `dv_pe` from `countrykey.attach_dv`, so the switch is one line.

On the annual basis:

- **Market cap at the Q1 2026 average** = Yahoo's market cap on the pull date ×
  (mean Q1 close ÷ close on the pull date), using one split-adjusted price series.
  This keeps Yahoo's handling of share classes and quote sub-units (London prices
  in pence, Johannesburg in cents). It assumes the share count did not change
  between Q1 and September 2026.
- **Currency.** 12% of firms quote in one currency and report in another (HKD
  vs CNY for Hong Kong-listed Chinese firms). Yahoo's market cap is in the
  *quote* currency, so it is converted into the reporting currency at the Q1 2026
  average exchange rate. `15_pull_annual.py` checks this on every build against
  Yahoo's per-share `trailingPE`, which is currency-consistent.
- **EV** = market cap + total debt − cash and short-term investments (FY2025
  balance sheet). This is the same definition Yahoo uses for the TTM basis.
- **P/E** = market cap ÷ net income attributable to common shareholders.
- **Two consistency checks** drop a firm's annual DVs: FY2025 revenue more than 3x away
  from TTM revenue (Yahoo's statements are sometimes in a different currency from its
  own label), or a one-day price move above 3x (a broken price series). 96 firms.
- `15_pull_annual.py` prints a cross-check of annual vs TTM EV/Sales for the same
  firms (single-currency firms only, since the TTM side is wrong for the others):
  median 1.02 (IQR 0.86-1.22) on the full run.

**Estimation samples.** `08_sample.py` applies the sample rules to the annual
basis and writes `output/analysis_sample.csv`, the exclusion ledger and the
attrition and descriptive tables. Rules, reasons and costs are in
`SAMPLE_DEFINITION.md`. Run `08_sample.py --rates` once first: it writes the Q1
2026 USD rates used for the size control.

**Estimation.** The specifications, predicted signs and reading rules are fixed in
`ANALYSIS_PLAN.md`, committed before any regression was run. `09_estimate.py` fits
M1–M5 for the three multiples. It uses OLS with sector fixed effects,
country-clustered standard errors on t(G − 1), and a wild cluster bootstrap for the
tests of record. Output: `output/results_main.xlsx`, plus the raw statsmodels output
in `output/estimation_raw.txt`. `10_robustness.py` re-runs the tests of record under
every check in the plan, including the subsamples by market development, region and
sector (Deviation 1), each with a wild cluster bootstrap p:
`output/results_robustness.xlsx`, `output/robustness_raw.txt`. `11_conditional.py`
runs the exploratory interaction tests of Deviation 2 (corruption × disclosure,
corruption × analyst coverage, dispersion × corruption):
`output/results_conditional.xlsx`, `output/conditional_raw.txt`. Run order:
`08_sample.py` → `09_estimate.py` → `10_robustness.py` → `11_conditional.py`.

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

On the TTM basis, Yahoo's market cap and EV are in the quote currency while
revenue and EBITDA are in the reporting currency, so TTM EV multiples are wrong
for firms where the two differ (Infosys on NSE: EV/Sales 211). That basis is kept
for comparison only and is not corrected. The annual basis converts explicitly
(see above). The size control is in USD (`08_sample.py`).
