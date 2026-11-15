# Insight log — descriptive analysis (stage 9)

One entry per chart or table: what it shows, and the next question it raises.
Numbers are from `Output/9. Descriptive statistics/` and are reproduced by
rerunning steps 9.1–9.8 in order. "Tier 3" = provisional model-eligible firms
(defined in 9.1; not yet the estimation sample, which is built in stage 10).
Updated in place; newest at the bottom.

---

**15 Nov 2026 · 9.1 Firm table.** Stage 8 joins cleanly: 8,418 firms, 5,713 with
all three ratios, both exactly as in the Pipeline overview. Tier 3: EV/Sales 5,543,
EV/EBITDA 5,160, P/E 5,603. **Taiwan's 501 EV/Sales firms are all outside tier 3**,
because they have no World Bank macro data.
*Next:* decide whether Taiwan enters the models without macro controls (robustness)
or not at all.

**15 Nov · 9.2 Coverage and signs.** **India loses 521 of 561 firms** because there is
no balance sheet dated at the end of the twelve months; Indian firms publish balance
sheets half-yearly (March, September). No other country comes close: the UK loses 27%,
Ireland 24%, Australia 15%, the US 5%. Loss-makers: 1,117 firms have net income ≤ 0
(no P/E) and 494 have EBITDA ≤ 0 (no EV/EBITDA). There are 184 negative EV/Sales
values, all from a negative EV, and 48 negative EV/EBITDA values.
*Next:* ask Pavlo whether half-yearly reporters may use the latest balance sheet
before the end of the twelve months (March 2026). This is a question for him,
because it changes step 8.4–8.6.

**15 Nov · 9.3 Distributions.** All three ratios are heavily right-skewed in levels
(skew 47–69) and close to symmetric in logs (skew 0.4–1.3). Tier-3 medians are
EV/Sales 2.1x, EV/EBITDA 11.2x and P/E 18.4x.
*Next:* log ratios as dependent variables; outlier treatment is then a second-order
choice (see 9.7).

**15 Nov · 9.4 Countries and regions.** Country medians spread by a factor of about
4 on EV/Sales: Japan 1.05x and Korea 1.2x at the bottom, India 4.0x (21 firms),
Israel 3.9x and Canada 3.1x at the top. The **US premium over Western Europe is not
sector mix**:

| | raw gap | within-sector gap |
|---|---|---|
| EV/Sales | +56% | +53% |
| EV/EBITDA | +45% | +63% |
| P/E | +28% | +27% |

All within-sector gaps have p < 0.001 (HC1).
*Next:* see whether the US gap survives firm characteristics (growth, size, ROA).
That is the regression stage, not this one.

**15 Nov · 9.5 Sectors and country × sector.** Sector medians differ by a factor of
3–4. On EV/Sales the order is real estate (non-REIT) 4.5x, technology 3.9x and
utilities 3.7x at the top, consumer cyclical 1.2x at the bottom. In the heat-map,
**Japan and Korea sit below the global sector median in almost every sector**
(0.4–0.7x). The low country medians are therefore not a sector-composition effect.
Canada's basic materials sit at 2.4x the global sector median.
*Next:* the country effect within sector is the descriptive counterpart of H1/H2:
does it line up with corruption and disclosure?

**15 Nov · 9.6 Subgroup splits.** Country fixed effects alone explain 8–10% of the
variance of the log ratio, sector alone 11–12%, both together 18–19%. Adding five
firm variables (size, ROA, growth, volatility, leverage) brings this to 29–35%.
**Most variation is within country-sector cells.** By tercile, higher growth and
higher volatility go with higher multiples (P/E: 15.5x in the low-volatility
tercile vs 27.8x in the high one), and larger firms with lower ones. ROA is
U-shaped for EV ratios.
*Next:* the volatility pattern runs against the discount-rate story. It is
probably growth firms being riskier, and needs the multivariate model.

**15 Nov · 9.7 Data-quality sensitivity.** The price-window flags touch very few
firms: 55 stale windows (43 with EV/Sales), 40 without an FX rate, 2 with too few
days, 0 with a jump. In logs, the outlier treatment barely matters: mean log
EV/Sales is 0.765 with no treatment and 0.751 after trimming 3/97. In levels it
matters a lot: the mean goes from 15.8 to 3.3.
*Next:* winsorise 1/99 as the main choice, trim 1/99 and 3/97 as robustness.

**15 Nov · 9.8 Correlations and VIF.** Corruption (5-year average) vs ln GDP per
capita correlates at 0.86 (52 countries). This is the same collinearity as in the
annual design (0.859). VIFs are 5.6 for corruption and 4.8 for GDP with 5-year
averages, and 4.3 / 4.3 with last values. Corruption vs disclosure is −0.13 across
countries. Last values and 5-year averages correlate at 0.996–0.998, so the window
choice is nearly immaterial for levels.
*Next:* report corruption with and without GDP per capita (as pre-registered).
