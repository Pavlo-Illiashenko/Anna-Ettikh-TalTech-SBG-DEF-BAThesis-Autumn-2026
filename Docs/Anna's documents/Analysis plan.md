# Analysis plan — committed before any regression was run

Written 2026-10-22, against the estimation samples in `SAMPLE_DEFINITION.md`
(commit `019d4fa`). It is committed **before** `09_estimate.py` exists, so git
history shows that the specifications, the predicted signs and the rules for
reading the results were fixed before any coefficient was seen. Deciding the
expected sign after seeing the results is the failure the assessment criteria
call "subjective opinion pretending to be objective". This file is the record
that it did not happen.

Anything changed after results exist is listed in the **Deviations** section at
the end, with the reason. Nothing above that section is edited.

## Dependent variables

ln EV/Sales (**primary**), ln EV/EBITDA, ln P/E. All are winsorised at 1/99 within
their own estimation sample, then logged (`08_sample.py`). Every specification is
run on all three. The hypothesis tests of record use EV/Sales, the largest and
best-covered sample. The other two are reported in full as corroboration.

## Variables and predicted signs

| Variable | Definition | Prediction |
|---|---|---|
| **control of corruption** | World Bank WGI, higher = **cleaner** | **H1: β > 0** (weaker control of corruption → lower multiples) |
| **disclosure index** | World Bank extent-of-disclosure, 0–10 | **H2a: β > 0** |
| **ln forecast dispersion** | ln(0.01 + (target high − target low) / target mean), firms with ≥ 2 analysts | **H2b: non-directional.** A: β < 0 (information risk priced). B: β > 0 (optimism persists, Miller). C: β = 0 (rational price-setting, Diamond & Verrecchia) |
| size | ln total assets, USD | not predicted |
| leverage | total debt / total assets | not predicted |
| profitability | ROA | + |
| growth | FY2025 revenue growth | + |
| ln GDP per capita, GDP growth, inflation | World Bank | controls, not interpreted |
| sector | Yahoo sector dummies | fixed effects |

**Why ≥ 2 analysts for H2b.** With one analyst, high = low, so dispersion is 0 by
arithmetic: 646 of the 647 one-analyst firms in the EV/Sales sample. That zero
says nothing about agreement. Analyst following enters the H2b model as ln(number
of analysts), so coverage is held constant.

**Why 0.01 inside the log.** Dispersion can be exactly 0 with two or more analysts
too (identical targets). The offset is fixed here, before estimation, so it cannot
be tuned.

## Specifications

Each is OLS with sector fixed effects and standard errors clustered by country.

| Model | Adds | Purpose |
|---|---|---|
| M1 | firm controls | baseline; how far firm fundamentals go |
| M2 | + control of corruption, GDP growth, inflation | H1 without the development control |
| **M3** | + ln GDP per capita | **H1 test of record**: the conservative version, since corruption and ln GDP per capita correlate at 0.86 |
| **M4** | + disclosure index | **H2a test of record**, and H1 holding disclosure fixed |
| **M5** | firm controls + ln analysts + ln dispersion + **country fixed effects** | **H2b test of record**: identified within countries, so every country-level variable, corruption included, is absorbed. Firms with ≥ 2 analysts |

M2 and M3 are both reported for every dependent variable, whatever they show.

## Inference

- Country-clustered (CR1) standard errors. **34 clusters** (36 for P/E), so
  *t*-statistics are compared with *t*(G − 1), not the normal.
- **Wild cluster bootstrap** (restricted, Rademacher weights, 9,999 draws) for the
  H1, H2a and H2b coefficients of record, because 34 clusters is at the low end
  for asymptotic cluster-robust inference (Cameron & Miller 2015). Where the two
  disagree on significance at 5%, the bootstrap p-value governs, and both are
  reported.
- Significance level 5%, two-sided for every test, including the directional
  H1 and H2a. Coefficients are reported with 95% confidence intervals.

## How each hypothesis will be read

- **H1** is *supported* if β(control of corruption) > 0 and significant in M3 for
  EV/Sales. A positive and significant β in M2 that loses significance in M3 is
  reported as **"not separable from the development gradient"**, not as support.
  A significant negative β is reported as contradicting H1.
- **H2a** is *supported* if β(disclosure index) > 0 and significant in M4 for
  EV/Sales. The Doing Business data problems (`SOURCES.md`) are stated alongside
  any H2a result, whichever way it goes.
- **H2b**: a significant negative β is evidence for Prediction A, a significant
  positive β for B, and a non-significant β for C. **A non-significant β is read
  as C only if its 95% confidence interval lies entirely within ±0.05.** β is an
  elasticity, so that means a doubling of dispersion moves the multiple by less
  than about 3.5% (0.05 × ln 2). The threshold is fixed now. If the interval is
  wider, the result is reported as **inconclusive**, not as support for C.
- Sector and firm-control coefficients are reported but carry no hypothesis.

## Robustness (reported in an appendix; the text summarises)

1. Random-intercept multilevel model (firms in countries) for M3 and M4.
2. Minimum firms per country of 10 and of 30, instead of 20.
3. Without China (27% of each sample).
4. Without the 470 firms whose Yahoo country differs from their ISIN domicile
   (decision D0; also the cross-listing concern, Doidge, Karolyi & Stulz 2004).
5. Trimming at 1/99 instead of winsorising.
6. Financials and REITs included in the EV/Sales sample.
7. Corruption coefficient with ln GDP per capita **and** a country random intercept
   together (the most demanding version).

H-share instead of A-share lines, and Taiwan on substitute data, wait on the
supervisor's decisions D2 and the A/H rule. They are added as deviations if run.

**Robustness results never replace the test of record.** If a check reverses a
result, both are reported, and the discussion says so.

## Known limitations, fixed in advance

- **Timing of the H2b measure.** Analyst price targets come from the September
  2026 `.info` snapshot, while the multiple is priced at the Q1 2026 average. The
  dispersion is therefore measured about six months *after* the price. This is
  stated as a limitation of H2b, not corrected.
- One cross-section: every result is an association, never an effect.
- Corruption and development cannot be fully separated in a single cross-section
  (corr 0.86); M2 vs M3 makes the size of the problem visible.

## Deviations

**1. Subsample slicing added (2026-10-26, after the baseline results were seen).**
The supervisor's design (16 June 2026) lists robustness by region, by market
development and by sector; this plan omitted them. Added to `10_robustness.py`:
developed and emerging markets separately; each region left out in turn (Japan is one
country and North America two, too few clusters to estimate a country-level
coefficient within them); and each sector on its own. Because several slices have
few clusters (emerging markets: 12), every slice also gets the wild cluster bootstrap
p-value (same settings as the tests of record). **The tests of record and their
readings are unchanged**; the slices are reported in the appendix and summarised in
the text. Result: 6 of 147 slice estimates have a bootstrap p below 0.05, about the
number expected by chance (7.4). None is a positive H1 coefficient.

**2. Exploratory conditional tests (2026-10-26, written before they were run).**
H1 is reframed in the text as information reliability (corruption read as a sign of an
unreliable information environment, the supervisor's 16 June framing). H1's predicted
sign and its test of record do not change. The supervisor noted the link is "probably
conditional on other factors", so three interactions are added, all exploratory, in
`11_conditional.py`:

| Test | Base model | Added term |
|---|---|---|
| C1 | M4 | control of corruption × disclosure index |
| C2 | M3 + ln analysts | control of corruption × ln analysts |
| C3 | M5 | ln dispersion × control of corruption (main effect absorbed by country FE) |

Both variables in each product are centred at their sample means before multiplying, so
the main effects keep their meaning at the average. C2 uses firms with at least one
analyst. Every estimate is reported for all three DVs (9 interaction coefficients), with
the CR1 and the wild cluster bootstrap p (9,999 draws); the bootstrap governs. No
interaction is a hypothesis: a significant one is described as a conditional association
to be tested in future work, not as support for or against H1, H2a or H2b.

**3. Data basis moved to trailing twelve months (2026-11-16, written and committed before
any regression on the TTM data was run).** At the meeting of 5 November 2026 the supervisor
replaced the FY2025 annual basis with his trailing-twelve-month pipeline (stages 1–8,
`Docs/Pipeline overview.md`): twelve months ending May–August 2026, priced over the two
calendar months after, same-date balance sheet, all in USD. The hypotheses, predicted
signs, models M1–M5, inference (CR1 on t(G − 1); restricted wild cluster bootstrap,
Rademacher, 9,999 draws for the tests of record), the readings and the H2b ±0.05 band are
**unchanged**. What changes:

| Item | FY2025 plan | TTM |
|---|---|---|
| control of corruption | WGI, latest | `corruption_avg5` (WGI 2021–2025 mean) |
| disclosure index | Doing Business, latest | `disclosure_last` (2019, the last survey) |
| ln GDP per capita, GDP growth, inflation | latest year | 5-year means 2021–2025 (`ln_gdppc_avg5`, `growth_avg5`, `inflation_avg5`) |
| growth | FY2025 revenue growth | year-on-year growth of the last quarter of the twelve months (8.7) |
| ln analysts, ln dispersion | September snapshot | 26 October 2026 snapshot (8.8): about two months after most price windows, not six |
| timing | one fiscal year | **end-month dummies (May, July, August; June = base) and a rebuilt-from-quarters dummy in every model** |
| sample rules | `SAMPLE_DEFINITION.md` | `Input/10. Estimation sample/Sample rules.xlsx` (same rules where they carry over: sign rule, financials/REITs out of EV ratios, ≥ 20 firms per country applied last, winsorise 1/99, log DVs; new: price-window flags) |
| clusters | 34 (P/E 36) | about 31 (P/E 33) |

Robustness list: checks 1–3 and 5–7 carry over unchanged. **Check 4** (firms whose
Yahoo country differs from their ISIN domicile) cannot be built, because the TTM outputs
carry no ISIN country; it is replaced by its closest available proxy, **without the
firms whose price currency differs from their statement currency** (743 firms with a
ratio, mostly mainland Chinese firms listed in Hong Kong: a listing venue outside the
reporting home). Added for the TTM design: firms with a price-window flag reinserted;
macro variables as last values instead of 5-year means; volatility and the market z-score
added to the firm controls; June-ending firms only; without the United States; Taiwan in
M1 + institutions without macro controls (Taiwan has no World Bank macro data); trimming
at 3/97 (Lee & Ng 2009). Matching (entropy balancing of firms in high- vs low-control-of-
corruption countries on size, ROA, growth, leverage and sector) is added as an
illustrative check suggested by the supervisor, not as a test of record.

India: 521 of 561 Indian firms have no balance sheet dated at the end of the twelve months
(half-yearly reporting), so India enters with 40 firms at most; whether half-yearly
reporters may use an earlier balance sheet is open with the supervisor. If that changes,
stage 8 onward is rerun and recorded here as a further deviation.

**4. One final sample, country comparison, and two checks asked for at the pre-defence
(2026-12-11, written before any of the new results below were produced by the pipeline).**
Sources: the supervisor's feedback of 23 November 2026 and the pre-defence discussion of
27 November 2026. Hypotheses, predicted signs, models M1–M5, the inference for the tests of
record and the reading rules are **unchanged**.

*Seen before this was written:* in an exploratory in-memory run on 11 December, P/E without
financial firms, the residual version of M3, the EV/Sales country gaps and the September
dispersion snapshot. *Not seen:* the later price window and the earlier-balance-sheet
results.

| Item | Until now | From now on |
|---|---|---|
| Sample | one sample per ratio; financial firms and REITs kept for P/E | **one final sample**: no financial firms or REITs for any ratio; a firm needs at least one usable ratio; a ratio can be missing for a firm that stays in; the 20-firm minimum is counted once, on the final sample |
| Winsorising | within each ratio's sample | each variable once, at 1/99, on the final sample |
| Tables and figures | figures from the sample before the country minimum | every table and figure from the final winsorised sample |
| Country comparison | raw medians; US vs Western Europe | per country: raw median, sector-reweighted median (sector mix of the final sample), and the gap to US firms from ln ratio = country dummies + sector + size, leverage, ROA, growth + timing dummies, as exp(b) − 1 |
| Economic size | interquartile move | one-standard-deviation move, exp(b × SD) − 1 |

*Confidence intervals of the country gaps.* The supervisor asked for country-clustered
errors. A country dummy is constant within its own cluster and zero elsewhere, so the
residuals of that cluster sum to zero and the clustered variance of its coefficient is
artificially small. The gaps are therefore reported with heteroskedasticity-robust (HC1)
intervals; the clustered errors are written next to them in the output.

*Residualised corruption.* Control of corruption is regressed on ln GDP per capita across
the countries of the sample and the residual replaces it in M3 and M4. Because ln GDP per
capita stays in the model, the coefficient of the residual equals the M3/M4 coefficient of
corruption exactly; only the GDP coefficient changes. It is reported as an explanation of
what M3 estimates, not as an additional test.

*New checks (the tests of record stay the tests of record whatever these show):*
- **Later price window.** Firms with twelve months ending in June 2026, priced at the
  average close from 1 September to 26 October 2026 instead of July–August, with the
  exchange rates of the same days. Most results are published by then.
- **Latest balance sheet.** Firms without a balance sheet at the end of the twelve months
  use the latest one dated up to six months earlier, with its share count, debt, cash and
  assets. A share count more than 25% away from Yahoo's own count is not used (the rule of
  step 8.4).
- **September dispersion.** M5 with the analyst targets collected on 22–23 September 2026,
  and the correlation of the two snapshots.

*Reporting.* The thesis text reports seven checks (later price window, latest balance sheet,
without the United States, without China, latest country values, multilevel model, developed
and emerging markets separately). All earlier checks are still run, stay in the output of
11.2, and the thesis says that they were run and what they show. Entropy balancing (11.4)
is left out of the thesis, subject to the supervisor's agreement.

*Added on 11 December 2026 after the results above were seen (exploratory, not a test of
record):* M2 with ln GDP per capita in place of control of corruption, with the strict (wild
cluster bootstrap) p-value for every country variable of M2 and M3. Reason: the strict test
had only been applied to the hypothesis variables. In M3 ln GDP per capita is significant in
the ordinary test but not in the strict one (p = 0.13 / 0.48 / 0.30), so the two overlapping
variables must be judged by the same standard. Result: each of the two is significant in the
strict test when it stands alone, for all three ratios, and neither is when both are in the
model. The latest-balance-sheet check was also repeated without India, to see whether India
explains it.

*Results of the new checks.* Later price window: every reading unchanged. Latest balance
sheet (5,440 → 6,092 firms, India 21 → 468): H1 and H2b unchanged; the disclosure coefficient
becomes significantly negative in the strict test for EV/Sales and P/E (opposite to H2a).
September dispersion: H2b unchanged; the two snapshots correlate at 0.92.

**5. How much of the country differences the country variables account for (2026-12-11, added
after all results above were seen; descriptive, not a test).** The thesis gets a first,
descriptive research question: how large are the differences between countries once sector and
firm characteristics are held equal (step 10.3)? The three existing questions, the hypotheses
and the tests of record are unchanged. To link the two parts, step 10.3 also reports, per
ratio, the share of the R-squared added by country dummies that the five country variables of
M4 reach on their own, and the gap to US firms that remains after M4. Seen before writing
this: an in-memory run giving shares of 62–70% (53–57% without China and the United States).
It describes the fit in this sample with 31 countries and implies no cause.

*Result and its limit.* Weighted by firms, the spread of the country gaps halves after M4
(EV/Sales 0.33 → 0.17). Counting each country once it does not shrink (0.30 → 0.30), and the
remaining gap of some small countries is larger than before (Ireland, Singapore, Sweden). M4
is fitted on firms, so it fits the large markets. Both ways of counting are reported.
