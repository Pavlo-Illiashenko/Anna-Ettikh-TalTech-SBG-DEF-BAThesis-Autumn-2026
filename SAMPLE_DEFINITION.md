# Sample definition

How the three estimation samples are built from the repaired cross-section, and
what each rule costs. Code: `08_sample.py`; settings: `config.py`. Every count
below is produced by the code and can be read off `output/exclusion_ledger.csv`
(long format: dv, step, rule, country, n_dropped) and `output/sample_tables.xlsx`.

Basis: FY2025 annual financials priced at the Q1 2026 average (`config.BASIS =
"annual"`, `15_pull_annual.py`). Starting point: **9,718 firms** in 59 countries
(9,971 holdings in scope → 9,727 resolved on Yahoo → 9,718 after the nine Thai
NVDR duplicates; `countrykey.repaired()`).

Rules marked **PROPOSED** await the supervisor and are implemented as switches.

## Result

| | EV/Sales | EV/EBITDA | P/E |
|---|---:|---:|---:|
| Firms in cross-section | 9,718 | 9,718 | 9,718 |
| 1 · same company listed twice | −203 | −203 | −203 |
| 2 · no country | 0 | 0 | 0 |
| 3 · multiple missing or non-positive | −580 | −1,696 | −1,547 |
| 4a · financial firms | −843 | −231 | kept |
| 4b · REITs | −286 | −261 | kept |
| 5 · no sector | −61 | −49 | −43 |
| 6 · country variables missing (incl. Taiwan) | −518 | −479 | −478 |
| 7 · firm controls missing | −168 | −158 | −197 |
| 8 · country below 20 firms | −116 | −113 | −108 |
| **Estimation sample** | **6,943** | **6,528** | **7,142** |
| Countries | 34 | 34 | 36 |

Each firm is charged to the first rule it fails, in the order above, so the
columns sum exactly. Before any of these decisions the usable counts are 9,116 /
7,967 / 8,146, matching `15_pull_annual.py`.

## The rules

### 1 · One line per company

**203 companies appear twice**: 138 of them Chinese (A-shares in Shanghai or
Shenzhen and H-shares in Hong Kong), plus ADRs next to home listings (Infosys,
Tenaris, Banco Bradesco) and dual share classes (Alphabet, Schindler). Each pair
has identical FY2025 statements, and counting both would double-weight those
companies, three-quarters of them in one country.

*Identity* is the FY2025 statements: identical revenue, net income and total
assets. Matching on company name was tried and rejected, because it fails in
both directions. Short names pair different companies (SPG, TRS, TSC and YTL
each name two unrelated firms) and miss A+H pairs, which carry different names
on each exchange.

*Kept line*, in order of preference: listed on an exchange in the firm's own
country; quoted in the currency it reports in; the larger Q1 2026 market cap.
For China this keeps the A-share. A-shares have historically traded at a premium
to H-shares, so a robustness run keeping the H-share line is worth reporting.

### 2 · Country (decision D0)

A firm's country is Yahoo's `country`, i.e. where it is listed and operates, not
the ISIN's legal domicile (`countrykey.py`). This reassigns 470 firms, including
150 Chinese companies with Cayman ISINs. No firm is lost: the 61 rows with no
Yahoo country are all recovered from an ISIN that the exchange suffix
corroborates.

### 3 · Sign rule (D3)

A multiple is kept only if enterprise value and the denominator are both
positive (for P/E, positive earnings). A negative multiple has no valuation
interpretation. EBITDA and earnings are the costly denominators: −1,696 and
−1,547, against −580 for sales. This is why EV/Sales is the primary dependent
variable.

### 4 · Financial firms and REITs (D4) — PROPOSED

Excluded from both EV multiples, kept for P/E. For a bank, debt is an operating
input, not a financing choice, so enterprise value does not measure what it
measures for other firms. Financials are firms in Yahoo's Financial Services
sector; REITs are firms whose Yahoo industry starts with "REIT". The EV/EBITDA
cost is small (−231 financials), because few financials report positive EBITDA
anyway. The decision is about construct validity, not sample size.
`config.EV_EXCLUDE`.

### 5 · Sector

Firms without a Yahoo sector cannot receive a sector dummy (43–61 firms).

### 6 · Country variables, and Taiwan (D2) — PROPOSED

The baseline needs control of corruption (World Bank WGI), GDP per capita, GDP
growth and inflation. **Taiwan accounts for 491 of the 518 EV/Sales firms lost
here.** The World Bank publishes nothing for Taiwan. The rest are offshore
domiciles (Bermuda, Cayman, Channel Islands, Isle of Man, Monaco).

Taiwan is excluded by default (`config.TAIWAN = "exclude"`). Keeping it needs
substitutes: Transparency International's CPI for corruption, and IMF WEO for
the macro series. CPI is on a different scale (0–100) from WGI (−2.5 to 2.5), so
the two can't share a column. CPI also partly draws on the same sources, so
agreement between them isn't independent corroboration. These substitutes are
not pulled yet.

The H2 measures (`disclosure_index`, `forecast_dispersion`, `analyst_following`)
are **not** sample conditions. They are missing for some firms, and their own
specifications report their own n.

### 7 · Firm controls

All from the FY2025 statements (step 15):

| Control | Definition |
|---|---|
| size | ln total assets in USD (Q1 2026 average rate, `output/usd_rates_q1.csv`). Not market cap, which is the numerator of P/E and most of EV, and so would correlate with every multiple by construction |
| leverage | total debt / total assets |
| profitability | net income / total assets (ROA) |
| growth | FY2025 revenue / FY2024 revenue − 1 |

Leverage is the control most often missing, where Yahoo's balance sheet has no
Total Debt line. Growth comes next, because it needs a prior-year income statement. The
two firms reporting in Georgian lari have no USD rate on Yahoo in any direction.
They already lack a Q1 market cap, so they have no multiple either.

### 8 · Minimum firms per country (D1)

**At least 20 firms per country, applied per dependent variable after every
other rule.** The corruption and macro variables are country-level. A country
with 5 firms contributes a noisy country mean to a coefficient identified across
countries, and it is one of the clusters the standard errors rely on. Dropping
countries below 20 costs 1.6% of firms (116 for EV/Sales). The threshold was set
before any regression was run.

Losses at 20 (EV/Sales): Chile 18, Poland 17, Qatar 12, Portugal 11, Kuwait 11,
Luxembourg 9, UAE 9, Iceland 7, Romania 5, Czech Republic 4, Hungary 3, Macau 3,
Colombia 3, Uruguay 2, Mongolia 1, Cambodia 1. Chile and Poland fall just short.

Robustness slices, reported alongside the baseline:

| | EV/Sales | EV/EBITDA | P/E |
|---|---:|---:|---:|
| ≥10 firms | 7,012 firms, 39 countries | 6,594, 39 | 7,216, 41 |
| **≥20 (baseline)** | **6,943, 34** | **6,528, 34** | **7,142, 36** |
| ≥30 firms | 6,731, 26 | 6,321, 26 | 6,963, 29 |

### Tails and functional form (D3)

Within each estimation sample, the multiple and the continuous firm controls
(leverage, ROA, growth) are winsorised at the 1st and 99th percentiles
(`config.WINSOR`), and the multiple enters in logs. Raw maxima reach 102,474
(EV/Sales) and 19,736 (P/E), so winsorising is required. Logs make coefficients read as proportional
associations. Trimming instead of winsorising is the robustness alternative.

### Staleness (D3b)

On the annual basis the fiscal-year rule caps staleness by construction: FY2025
ends in calendar 2025, so financials are at most 12.5 months older than the
middle of the Q1 2026 price window (median 1.5). The >18-month cut-off considered
for the trailing-twelve-month basis is not needed here. If
`config.BASIS = "ttm"` is chosen instead, it has to be revisited.

## Is the attrition related to the treatment variable?

Only losses to missing data can bias the sample against corruption: an unusable
multiple, no sector, or missing firm controls. Exclusions by design (listed twice,
financials, REITs, Taiwan, small countries) are rules, not data loss.

Per country, among firms not excluded by design, the share lost to missing data is
correlated with control of corruption across countries with at least 20 such firms
(`sample_tables.xlsx`, sheet `06_attrition_test`):

| | Countries | Median country loss | corr with corruption | Rank corr |
|---|---:|---:|---:|---:|
| EV/Sales | 34 | 10.7% | 0.08 | −0.01 |
| EV/EBITDA | 37 | 21.2% | −0.11 | −0.15 |
| P/E | 38 | 15.1% | 0.03 | 0.08 |

**None is distinguishable from zero.** By World Bank income group the loss runs
*against* the naive expectation. For EV/Sales it is 12.5% in high-income countries,
6.7% upper-middle and 5.4% lower-middle. Lost firms are somewhat smaller by market
cap than retained ones (EV/Sales: median USD 2.0bn against 2.9bn), and
over-represent Japan, where Yahoo's balance sheets more often lack a Total Debt line.
Sheet `05_retained_vs_lost` has the full comparison.

## Collinearity in the firm-level specification

China is about a quarter of each sample, so the country variables correlate more
across firms than across countries: corruption ↔ disclosure is −0.52 across firms
against −0.30 across the 34 countries. The regression sees the firm-level version.
VIFs of the firm-level specification, without sector dummies (sheet
`09_vif_firm_level`): **all below 5**. The largest is ln GDP per capita at 4.6–4.7,
with control of corruption at 4.3–4.6, which falls to 2.2–2.3 without GDP per
capita. Hence the corruption coefficient is reported with and without it.

## Data correction made while building this (2026-10-21)

`15_pull_annual.py` had assumed Yahoo's `marketCap` was already in the
reporting currency. It is in the **quote** currency. For the 12% of firms that
trade in one currency and report in another, the market cap is now converted at
the Q1 2026 average rate. The earlier check that "confirmed" the assumption was
circular: Yahoo's own `enterpriseToRevenue` is built from the same mixed-currency
market cap (Infosys on NSE: 211).

The non-circular check is Yahoo's per-share `trailingPE`. Against it, the share of
cross-currency firms with an annual P/E more than 3× away fell from 32% to 8.1%,
against 5.8% for single-currency firms. 830 market caps changed, the typical one
by the HKD→CNY rate (×0.85). Infosys's P/E went from 1,948 to 20. Usable counts
moved only slightly: EV/Sales 9,105 → 9,116, EV/EBITDA 7,959 → 7,967, P/E
unchanged. `15_pull_annual.py --build --offline` prints both checks on every
build.

The trailing-twelve-month basis (`BASIS = "ttm"`) uses Yahoo's `enterpriseValue`,
which has the same defect for these firms. It is not corrected.
