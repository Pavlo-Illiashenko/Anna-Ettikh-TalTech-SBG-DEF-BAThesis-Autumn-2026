# Pipeline overview

Anna Ettikh, BA thesis: *Predictors of valuation ratios: evidence from a global
sample of listed companies*. This note explains how the data are built, for a
reader who has not seen the project before. Last updated 4 November 2026.

## What the pipeline produces, and why

The thesis asks what explains the differences in valuation multiples between
firms and between countries. To test that, it needs for every listed firm in a
global sample three multiples (EV/Sales, EV/EBITDA, P/E), the firm
characteristics the literature uses to explain them (size, leverage,
profitability, growth, sector, analyst coverage, ownership, risk), and the
characteristics of the firm's country (income, growth, inflation, control of
corruption, disclosure rules). No database we have access to gives this for a
global sample, so the pipeline builds it: from a list of index holdings,
through Yahoo Finance and the World Bank, to one table with one row per firm
and every variable.

The pipeline runs in four blocks, in this order:

1. **Firms.** Decide which companies are in the sample and find each one on
   Yahoo Finance.
2. **Company data.** Download everything Yahoo has on them: financial
   statements, prices, analysts, ownership.
3. **Country data.** Download the country variables from the World Bank, give
   each firm a country and each currency an exchange rate.
4. **The sample.** Put every firm on the same twelve months, compute the
   multiples and the predictors, and collect them in one table.

The result is the firm table of stage 8 (one row per firm, every variable and
every flag, 8,418 firms). Every variable in it is defined in
`Docs/Variable definitions - TTM sample.xlsx`. What comes after it, the sample
rules, the descriptive analysis and the estimation, works on that table and is
not built yet.

## The four blocks

1. **Which firms.** The sample is the stock holdings of the Vanguard Total World
   Stock ETF (VT) on 31 August 2026: about 10,000 companies across 60+
   countries, each with its index weight. For each holding we found its ticker
   on Yahoo Finance and chose the company's main listing: 9,881 firms, 91.1% of
   the index weight.
2. **Company data.** From Yahoo: twelve-month and quarterly income statements and
   balance sheets, annual statements, yearly market caps, ten years of daily
   prices, and a summary per firm (analysts, ownership, governance).
3. **Country data.** From the World Bank: GDP per capita, growth, inflation,
   governance indicators and Doing Business indicators, with full history.
   Each firm gets a country (its headquarters) and every currency gets daily
   exchange rates to the US dollar.
4. **The TTM sample.** For the twelve months ending around June 2026, the
   valuation ratios (EV/Sales, EV/EBITDA, P/E) and their explanatory variables
   are built per firm: 8,418 firms, of which 5,713 have all three ratios.

Most of the work is not downloading but finding and fixing problems in the
data: firms whose twelve months end in different months, balance sheets that
are missing, share counts that do not match the price (share classes,
depositary receipts, splits), price series with unit switches and bad quotes,
noisy exchange rates.

## Three choices that shape the sample

**One period for every firm.** Yahoo keeps only each firm's latest twelve
months of figures, and fiscal years end in every month of the year, so a
sample built on fiscal years mixes periods up to a year apart. Trailing twelve
months can instead be put on almost the same period for almost every firm.
The study period is July 2025 to June 2026. Firms whose quarters end in other
months get the nearest twelve months (May, July or August 2026) and a dummy
for it; firms whose latest twelve months are older are not usable. Step 2.2
below shows the groups and their counts.

**Which price.** The average daily close over the **two calendar months after
the end of the twelve months**: twelve months ending June 2026 are priced over
July - August 2026, ending August over September - October. Exchange rates are
averaged over the same window. Two months, not three, so that every window is
already over. The window starts before many firms publish (about 45 days after
a quarter end), which matters little for valuation levels: prices already
reflect expected results. The same rule would apply to annual data (two months
after the fiscal year end).

**Only the balance sheet of the same date.** Total assets, debt, cash and the
share count come from the balance sheet dated exactly at the end of the twelve
months. Where there is none, the variables that need it are NA.

All amounts are converted to US dollars.

## How the project is organised

**Four folders, one job each.**

| Folder | What it holds |
|---|---|
| `Input` | Everything the scripts read that is not produced by them: the source file of the index holdings, and Excel tables with the judgment calls (rules and manual fixes, each with its reason) |
| `Scripts` | The Python scripts, one per step |
| `Output` | Everything the scripts produce: raw downloads and Excel tables to open and check |
| `Docs` | This overview, the variable definitions, and Anna's own documents |

**Numbered steps.** Inside `Input`, `Scripts` and `Output` the subfolders and
files carry the same numbers. Step `4.1` is `Scripts/4. Download prices/4.1. Daily prices.py`,
it writes to `Output/4. Download prices/`, and its judgment calls, if any, are
in `Input/4. Download prices/`. The numbers are the order in which the steps run.

**Each script stands on its own.** Every script starts with a description of
what it does and why, the exact files it reads (`Reads:`) and writes
(`Produces:`), and a configuration block with all paths and settings written out
in full. There is no shared configuration file and no script imports another;
steps pass data to each other only through files on disk. Any script can be
opened, read and run by itself. The details of each step (rules, thresholds,
examples of the problems it handles) are in its own header.

**The pipeline is linear.** Step N reads what earlier steps wrote. If something
must change, change it at the step where it arises (or in its Input table),
rerun that step, then rerun every step after it.

**Downloads are kept raw and are resumable.** Every reply from Yahoo or the
World Bank is saved unchanged, one file per firm or series, with the download
time. A rerun skips what is already saved, so an interrupted download continues
where it stopped and nothing is downloaded twice. Files named after a ticker
that Windows reserves (CON.DE, PRN.AX, COM7.BK) get a leading underscore.

**Nothing is dropped silently.** Problems are flagged in columns (1 = yes,
0 = no) and counted in a Summary sheet; a value that cannot be trusted is set
to empty (NA) rather than the firm being removed. All flags are collected in
the firm table of step 8.8, so the decisions on the sample can be taken at the
end, on the numbers.

## Step by step

### 1. Tickers: from index holdings to one Yahoo ticker per firm

| Step | Takes | Does | Produces |
|---|---|---|---|
| 1.1 Holdings | Vanguard holdings file (`Input/1. Tickers/vt_holdings.json`, copied from Vanguard's website) | Keeps common stock with a valid ISIN; drops preferred shares, rights, zero-valued and duplicate lines, each with a reason | 9,991 holdings |
| 1.2 ISIN search | Holdings | Searches Yahoo once per ISIN; lists every listing returned | Listings per holding (raw replies kept) |
| 1.3 Missing | Holdings the search did not find; exchange suffixes (Input) | Guesses tickers (Vanguard ticker + exchange suffix, share-class and number formats, name search) and checks each guess against Yahoo and the company name | Tickers for most missing holdings |
| 1.4 Metadata | All candidate listings | Downloads Yahoo's summary of each listing: name, country, sector, currencies, price, volume, market cap | One summary per listing |
| 1.5 Choose listing | Listings and summaries; listing overrides (Input) | Picks the main listing per holding: the most traded, not a secondary venue; looks for the home-market listing where only a foreign quote was found | One listing per holding, with flags |
| 1.6 Ticker list | Chosen listings | Merges holdings that lead to the same ticker into one firm; adds country, sector, industry, currencies | **9,881 firms** (the list every later step uses) |

### 2. Download financials TTM: twelve-month income statements

| Step | Takes | Does | Produces |
|---|---|---|---|
| 2.1 Financials | Ticker list | Downloads Yahoo's twelve-month income statement, quarterly income statements and quarterly balance sheets | One file per firm |
| 2.2 Twelve months | Downloads of 2.1; twelve-month rules (Input) | Gives each firm one set of twelve months (groups below) | 8,418 firms usable |

Which twelve months each firm gets depends on when its quarters end:

| Group | Firms whose quarters... | Twelve months used | Firms used | Weight | Not usable |
|---|---|---|---|---|---|
| 1 | end Mar/Jun/Sep/Dec, latest is June 2026 | Jul 2025 - Jun 2026, as given | 7,780 | 61.3% | 0 |
| 2 | end Mar/Jun/Sep/Dec, September 2026 already out | Jul 2025 - Jun 2026, added up from four quarters | 244 | 11.6% | 403 (Q3 2025 missing) |
| 3 | end Jan/Apr/Jul/Oct (Nvidia, Walmart) | Aug 2025 - Jul 2026 | 187 | 10.8% | 31 |
| 4 | end Feb/May/Aug/Nov (Oracle, Costco) | Jun 2025 - May 2026 (23) or Sep 2025 - Aug 2026 (184) | 207 | 2.4% | 20 |
| 5 | latest twelve months end March 2026 or earlier, or missing (half-yearly reporters in Japan and the UK) | - | 0 | 0% | 1,009 |
| **Total** | | | **8,418** | **86.2%** | **1,463 (4.9%)** |

Dummies for the end month (June is the base) and for figures added up from
quarters let the analysis test whether the timing matters.

### 3. Download financials 2025: annual statements (raw download, not used)

Downloaded so that a fiscal-year sample can be built later if wanted. Nothing
after this stage reads these files.

| Step | Takes | Does | Produces |
|---|---|---|---|
| 3.1 Annual financials | Ticker list | Downloads annual income statements and balance sheets (about four years); reused Anna's earlier download where available | One file per firm; 9,662 firms with a fiscal year ending in 2025 |
| 3.2 Annual market cap | Ticker list | Downloads Yahoo's market cap and enterprise value on each fiscal year end (shares then x price then) | Yearly market caps, about four years back |

### 4. Download prices

| Step | Takes | Does | Produces |
|---|---|---|---|
| 4.1 Daily prices | Ticker list | Downloads daily prices since 2016: close, dividend-adjusted close, volume, dividends, splits | One file per firm; inventory of coverage and large moves |

### 5. Firm-level information

| Step | Takes | Does | Produces |
|---|---|---|---|
| 5.1 Analysts and ownership | Summaries of 1.4 (no new download) | Extracts analyst numbers and price targets, institutional and insider ownership, governance risk scores | One row per firm, coverage by country (a snapshot of October 2026) |

### 6. Country-level data (World Bank, full history)

| Step | Takes | Does | Produces |
|---|---|---|---|
| 6.1 Macro | Series list (Input) | Downloads GDP per capita, GDP growth and inflation, 1960-2025 | One row per country and year |
| 6.2 Governance indicators | - | Downloads all Worldwide Governance Indicators (control of corruption and five others), 1996-2025 | One row per country and year |
| 6.3 Doing Business | - | Downloads all Doing Business indicators (incl. disclosure), 2003-2019; national and city rows kept apart | One row per country (or city) and year |

### 7. Country and FX

| Step | Takes | Does | Produces |
|---|---|---|---|
| 7.1 Country | Ticker list; country rules (Input) | Gives each firm one country: Yahoo's headquarters country, else the ISIN country; adds ISO codes; checks coverage in the World Bank data | Country per firm |
| 7.2 Exchange rates | Currencies of the firms; currency rules (Input: sub-units such as pence, fixed rates) | Downloads daily rates to the US dollar since 2015 for the 38 currencies the firms use (37 on Yahoo); removes one-day bad quotes; fixes the Qatari riyal at its peg | Daily rates per currency |

### 8. TTM sample: the variables for the twelve months ending mid-2026

| Step | Takes | Does | Produces |
|---|---|---|---|
| 8.1 Number of shares check | Balance sheets (2.1), summaries (1.4), prices (4.1) | Compares each firm's balance-sheet share count with Yahoo's count on the same day and price | Match / small / large difference per firm |
| 8.2 Errors and mistakes | Firms that differ (8.1) | Downloads Yahoo's share-count history; sorts each difference into split, genuine change, mistake or unresolved; drafts fixes | Verdict per firm; draft fixes |
| 8.3 Corrections | Verdicts; share count fixes (Input) | Applies split factors (only where prices are adjusted for the split) and the reviewed fixes | Corrected share counts |
| 8.4 Filter | Corrected counts | Sets counts that cannot be trusted to NA (no balance sheet, unexplained large difference) | Final share count per firm |
| 8.5 Price | Twelve months (2.2), prices (4.1), exchange rates (7.2) | Average price and exchange rates over the two months after the twelve months | Price per firm, with flags |
| 8.6 Dependent variables | Shares, price, statements | Market cap, EV, EV/Sales, EV/EBITDA, P/E; currency conversion | Ratios per firm |
| 8.7 Financial variables | 8.6, quarterly statements, summaries | Size, leverage, ROA, revenue growth | Financial variables per firm |
| 8.8 Other firm-level variables | 5.1, 7.1, prices; flags of 1.6, 2.2, 8.5, 8.6 | Sector, country, analysts, dispersion, ownership, governance, volatility, market z-score, dummies, and every flag of the pipeline (1 = yes, 0 = no) in one table | Other firm variables and all flags per firm |
| 8.9 Macro | 6.1 | Last value, 5- and 10-year averages, 10- and 20-year volatility of GDP per capita, growth and inflation | Macro variables per firm |
| 8.10 Institutions | 6.2, 6.3 | Control of corruption and disclosure index: last value and 5-year average | Institution variables per firm |
| 8.11 Descriptives | 8.6-8.10 | Tables of every variable (coverage, distribution, extremes, categories), to spot errors | Descriptive tables |

Every variable is defined in `Docs/Variable definitions - TTM sample.xlsx`.

### 9. Descriptive statistics: what the TTM sample looks like (added 15 November 2026)

All steps read the firm table of 9.1. Nothing is dropped: each firm carries three
sample tiers per ratio. Tier 1 is all firms; tier 2 is "the ratio exists"; tier 3 is
"provisional model-eligible" (ratio > 0, no financials/REITs for EV ratios, no
price-window flag, firm and country variables present). Tier 3 is not the
estimation sample; that is built in stage 10, once the sample rules are agreed.

| Step | Takes | Does | Produces |
|---|---|---|---|
| 9.1 Firm table | 8.5-8.10 | Joins the stage-8 tables on the ticker (checks 8,418 firms and 5,713 with all three ratios); adds tiers; missingness before any filter | One table, 8,418 firms |
| 9.2 Coverage and signs | 9.1 | Per ratio: why each firm has a positive, zero, negative or missing value; by country and sector | Reason counts |
| 9.3 Distributions | 9.1 | n, mean, sd, skewness, percentiles of the ratios (levels and logs) and of every explanatory variable | Tables; histogram of log ratios |
| 9.4 Countries and regions | 9.1; regions (Input) | Country and region medians and interquartile ranges; US vs Western Europe gap raw, reweighted to the US sector mix, and within sector | Tables; two figures |
| 9.5 Sectors and country x sector | 9.1 | Sector medians; country x sector medians (cells of at least 10 firms), relative to the sector's global median | Tables; two figures |
| 9.6 Subgroup splits | 9.1 | Median ratio by tercile of size, ROA, growth, volatility, analysts; R-squared of country, sector and firm variables | Tables; two figures |
| 9.7 Data-quality sensitivity | 9.1 | Firms per flag; five outlier treatments compared; missing balance sheets by country | Tables |
| 9.8 Correlations and VIF | 9.1 | Correlations (firm- and country-level); VIFs for three windows of the macro variables | Tables |

### 10–12. Final sample, regressions, thesis figures and dashboard (16 November 2026, changed 11 December: Deviation 4)

| Step | Takes | Does | Produces |
|---|---|---|---|
| 10.1 Sample rules | 9.1; sample rules (Input) | One final sample for all ratios: rules R3, R0, R1, R4–R7 on the firm; flow with index weight that reconciles 8,418 firms | 5,440 firms, 31 countries; EV/Sales 5,413, EV/EBITDA 5,030, P/E 4,555 |
| 10.2 Winsorise and transform | 10.1; settings and market grouping (Input) | Winsorises every variable once at 1/99 on the final sample, logs the ratios | Sheet Sample and one sheet per ratio; descriptives, country table, correlations, VIF |
| 10.3 Country comparison | 10.2 | Raw median, sector-reweighted median and adjusted gap to the US per country; robust (HC1) intervals | Countries, Steps, Country x sector, Correlations; raw output |
| 11.1 Baseline | 10.2 | M1–M5 of `Docs/Anna's documents/Analysis plan.md`, CR1 country clusters on t(G−1), wild cluster bootstrap for the tests of record, one-SD effects, residualised corruption | Tests of record, coefficient tables, raw output |
| 11.2 Robustness | 9.1, 10.1, 10.2 | Pre-registered checks plus the TTM additions of Deviation 3; slices with the bootstrap | Summary and long tables, raw output |
| 11.3 Conditional | 10.2 | Exploratory interactions C1–C3 (Deviation 2) | Interaction table, raw output |
| 11.4 Matching | 10.2 | Entropy balancing (illustrative; not reported in the thesis since December) | Balance and results tables |
| 11.5 Later prices and balance sheets | 10.1, 10.2 | Downloads closes 1 Jul–26 Oct 2026 and the balance sheets of firms without one at the end (run 11 Dec 2026) | Raw files, never published |
| 11.6 Timing and balance sheet checks | 9.1, 10.1, 10.2, 11.5, archive | Later price window, latest balance sheet, September dispersion, strict test for all country variables | Results, raw output |
| 12.1 Thesis figures | 10.2, 10.3 | Figures 1–5 at print size, captions; all from the final sample | PNGs, caption sheet |
| 12.2 Dashboard aggregates | 9.1, 9.4, 9.6 | Group statistics only, with an automated disclosure test (n ≥ 10, no firm fields) | JSON |
| 12.3 Dashboard page | 12.2 | Self-contained HTML atlas | HTML (published privately) |
| 12.4 PDF appendix | 12.1, 9.x, 12.2 | The same views as a static document | PDF |

## Where to pick up

**Update 11 December 2026: the supervisor's feedback of 23 November and the
questions of the pre-defence are built in** (one final sample, country comparison,
one-SD effects, residualised corruption, later prices, latest balance sheet); see
the 11 Dec entry in `Docs/Project log.md`. Steps 12.2–12.4 (dashboard, PDF) still
show the November sample.

**Update 15 November 2026: the descriptive analysis is done (stage 9).** Its
findings and the provisional sample rules are in `Docs/Anna's documents/Findings for
supervisor.docx`, and the reasoning per chart is in the *Descriptive findings*
section of `Docs/Project log.md`. The largest open data question it found: **India loses 521 of 561 firms**
because Indian firms publish balance sheets only half-yearly, so none is dated at
the end of the twelve months.

**The TTM sample is complete** through step 8.11. The next stage is the
estimation sample and the descriptive analysis: the sample rules (financial
firms and REITs, minimum firms per country, what to do with flagged firms such
as the 55 whose price window is mostly a frozen quote), outliers and
winsorising, all decided on the numbers and recorded in an Input table.

**Taiwan** has no World Bank macro data, so its 506 firms are NA in the macro
variables and drop out of any regression that uses them. The institutions
variables (control of corruption, disclosure) do cover Taiwan.

**Noted, not needed now.**

- The annual statements and market caps of stage 3 are downloaded but unused.
  If a fiscal-year sample is ever wanted: fiscal years end in all twelve months
  (December 7,025 firms, 58.7% of weight; March 1,788, 6.6%; the rest spread
  out), so it would be either firms with a December year only (6,946 firms,
  58.7%) or all firms with a fiscal year ending in 2025 (9,662 firms, 90.8%),
  each priced two months after its own year end, with year-end-month dummies.
- Prices (4.1) and exchange rates (7.2) were downloaded on 27 October 2026, so
  the September - October price window of the 184 firms whose twelve months
  end in August lacks its last three trading days. Minor. To refresh: delete
  the saved files, rerun 4.1 and 7.2, then stage 8.

## Documents

| File | Content |
|---|---|
| `Pipeline overview.md` | This note |
| `Variable definitions - TTM sample.xlsx` | Definition, type, values and formula of every variable and flag |
| `Anna's documents/` | Anna's own documents from her original pipeline: README, sample definition, analysis plan, thesis draft, electronic appendix, feasibility memo, problem and hypotheses note |

Anna's original scripts are kept in `Scripts/0. Archive` for reference; they
are not part of this pipeline.
