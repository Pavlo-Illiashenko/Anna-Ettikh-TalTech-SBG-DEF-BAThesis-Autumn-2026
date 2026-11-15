# Research problem and hypotheses: short note

Anna Ettikh, 26 October 2026, for Pavlo Illiashenko. Matches the draft of Chapters 1 and 2.

## Research problem

Valuation multiples differ widely across countries, and the gap is usually put down to "institutional quality" without saying which part of it investors price. Following your suggestion of 16 June, I read it as the quality of the information environment, which has three layers:

- **Reliability of reported figures.** Proxied by country-level control of corruption (World Bank WGI), read as a sign of weak enforcement and concealment, not as a political variable.
- **Statutory disclosure.** What the law requires firms to disclose (World Bank extent-of-disclosure index).
- **The firm's realised information environment.** Dispersion of analysts' price targets.

These layers are often treated as interchangeable. In my sample they are separable: across 34 countries, corruption and the disclosure index correlate at −0.30 and all variance inflation factors are below 5. Corruption is close to log GDP per capita (0.86), so its coefficient is reported with and without it. It is not known which layer a cross-country pricing pattern reflects.

## Objective

To determine whether the valuation multiples (EV/Sales, EV/EBITDA, P/E) of about 7,000 listed firms in 34 to 36 countries are associated with the reliability of the information environment, the statutory disclosure regime or the firm's own information environment, and which of the competing predictions about information quality the evidence supports.

## Research questions

1. **RQ1.** Is the reliability of the information environment, proxied by control of corruption, associated with valuation multiples after controlling for firm characteristics, sector and macroeconomic conditions?
2. **RQ2.** Are the statutory disclosure regime and the firm's own information environment associated with multiples, and is this distinguishable from reliability?
3. **RQ3.** Where theory predicts opposite effects of information quality, which prediction does the evidence support?

## Hypotheses

- **H1.** Weaker control of corruption is associated with lower multiples. Figures that cannot be trusted carry information risk, investors demand a higher return, and the multiple falls (Easley & O'Hara; Lambert, Leuz & Verrecchia; Lee & Ng).
- **H2a.** A stronger statutory disclosure regime is associated with higher multiples. More mandatory disclosure lowers information risk and the required return.
- **H2b.** Greater price-target dispersion is associated with multiples that differ systematically from comparable firms; no direction is predicted. Three predictions compete: lower multiples (A, information risk is priced), higher (B, unverifiable optimism is not corrected; Shleifer & Vishny, Diether, Malloy & Scherbina), or no difference (C, unbiased prices; Diamond & Verrecchia).

H1 and H2a are directional. H2b is not, because the literature supports all three outcomes. A zero is read as evidence for C only if its 95% confidence interval lies within ±0.05, and is otherwise reported as inconclusive. The specifications, signs and reading rules were fixed in a written analysis plan before any regression was run.

## Data and method in brief

Cross-section of FTSE Global All Cap firms (Vanguard VT holdings, 31 August 2026), with financials and prices from Yahoo Finance. Estimation samples: 6,943 firms for EV/Sales, 6,528 for EV/EBITDA and 7,142 for P/E. OLS with country-clustered standard errors, and a wild cluster bootstrap for the tests because there are only 34 to 36 clusters. H2b is tested with country fixed effects. Robustness covers a multilevel model, alternative sample rules and subsamples by development, region and sector. Three exploratory tests of whether the effects are conditional on each other are reported separately and are not hypotheses.

## What the draft finds

H1 has the opposite sign to the prediction (−0.350 for EV/Sales) and is not significant under the bootstrap. H2a is a precise null. H2b is inconclusive. I report H1 as it came out and do not change the hypothesis.

## For your view

1. Is a non-directional H2b acceptable, or should I commit to a direction?
2. Is the split of H2 into a country-level regime (H2a) and a firm-level measure (H2b) what you had in mind?
