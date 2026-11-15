# Defence Q&A: every material decision

One entry per decision a committee member may question: **decision → alternative →
why → effect**. Numbers are from `Output/9–11`, 16 Nov 2026; where Pavlo's answers on
17 Nov change a rule, this file is updated in place.

---

**1. Trailing twelve months instead of fiscal year 2025.**
- *Alternative:* FY2025 annual statements (the first design, 6,943 EV/Sales firms).
- *Why:* fiscal years end in every month, so a fiscal-year sample mixes periods up to a
  year apart. TTM puts 95% of the usable firms on July 2025–June 2026 (Pipeline overview,
  step 2.2).
- *Effect:* loses half-yearly reporters (1,009 firms). Same readings of all nine tests
  under both bases.

**2. Price = average close over the two calendar months after the twelve months.**
- *Alternative:* three months, or 4–6 months after the period as in Liu et al. (2002) and
  Bhojraj & Lee (2002).
- *Why:* every window had closed at the 27 Oct download. Levels already reflect expected
  results.
- *Effect:* part of the window precedes publication (~45 days after quarter end), stated
  as a limitation. The 184 August firms lack 3 trading days. A June-only robustness check
  gives the same readings.

**3. Balance sheet only from the same date as the end of the twelve months.**
- *Alternative:* the nearest earlier balance sheet.
- *Why:* share count, debt and cash must match the period.
- *Effect:* India keeps 40 of 561 firms; the UK loses 27% and Australia 15%. **Open with
  Pavlo.**

**4. FX: window-average rates.**
- *Alternative:* the spot rate at the period end.
- *Why:* the same window as the price average; one-day FX noise is averaged out.
- *Effect:* FX enters a ratio only when price and statement currencies differ (743 firms,
  mostly Chinese firms listed in Hong Kong). The identities were verified exactly (9.9).

**5. Negative or zero denominators → NA; negative EV dropped from EV ratios.**
- *Alternative:* keep negatives or use E/P.
- *Why:* a negative multiple has no valuation meaning and cannot be logged. This follows
  Liu, Nissim & Thomas (2002, p. 145), Bhojraj & Lee (2002, p. 416) and Lee & Ng (2009).
- *Effect:* loses 1,117 P/E and 494 EV/EBITDA loss-makers, 184 negative-EV firms.

**6. Winsorise 1/99 within each sample, then log.**
- *Alternative:* trimming at 1/99 (Liu et al.; Bhojraj & Lee) or 3/97 (Lee & Ng).
- *Why:* keeps n, and the threshold matches the literature.
- *Effect:* in logs, negligible (mean ln EV/Sales 0.765 → 0.751). Trimming at 1/99 and
  3/97 leaves every reading unchanged.

**7. Price-window flags excluded (stale, too short, no FX, jump).**
- *Alternative:* keep them.
- *Why:* a frozen quote is not a market valuation.
- *Effect:* about 35 firms per ratio; reinserting them changes nothing.

**8. Financials and REITs out of the EV ratios, kept for P/E.**
- *Alternative:* keep them.
- *Why:* EV is not meaningful when debt is operating.
- *Effect:* 917 EV/Sales firms; including them changes nothing.

**9. At least 20 firms per country, applied last.**
- *Alternative:* 10 or 30.
- *Why:* a country-level coefficient needs enough firms per cluster.
- *Effect:* removes 153 firms in 21 countries. With 10 and 30, the same readings.

**10. Country variables as 2021–2025 means.**
- *Alternative:* last values.
- *Why:* persistent environment; one-year shocks are averaged out.
- *Effect:* for corruption and GDP, r ≥ 0.996 with the last values. But H1 is more
  negative with last values (−0.33, bootstrap p 0.06). **Be ready:** it is not
  significant under the bootstrap, and it adds to the evidence that the sign is unstable.

**11. Disclosure = Doing Business 2019.**
- *Alternative:* none newer exists; the minority-protection index (r 0.77) comes from the
  same instrument.
- *Why:* it is the only cross-country de jure disclosure measure.
- *Effect:* the programme was discontinued over data irregularities. China = 10 and
  Switzerland = 0: state this before you are asked.

**12. No beta; volatility and market z-score as robustness controls.**
- *Alternative:* beta against a world index.
- *Why:* there is no single defensible market proxy across currencies and
  non-synchronous trading.
- *Effect:* adding volatility and the z-score moves H1 to about 0 and leaves H2a/H2b
  unchanged.

**13. Taiwan out of the macro models.**
- *Alternative:* IMF WEO macro data for Taiwan.
- *Why:* the World Bank publishes no data for Taiwan.
- *Effect:* 492 EV/Sales firms. In a model without macro controls, Taiwan in: H1 −0.07,
  not significant.

**14. Corruption and development (r 0.88).**
- *Alternative:* drop GDP per capita.
- *Why:* otherwise "corruption" may just be "being rich".
- *Effect:* M2 +0.26 (p .005) turns into M3 −0.13 (bootstrap p .43). The pre-registered
  reading is **"not separable from the development gradient"**.

**15. Wild cluster bootstrap with 31 clusters.**
- *Alternative:* plain cluster-robust p-values.
- *Why:* with few clusters, cluster-robust SEs over-reject (Cameron & Miller 2015). The
  bootstrap is Cameron, Gelbach & Miller (2008).
- *Effect:* the bootstrap turned cluster-significant H2a (p 0.03) into not significant
  (p 0.14).

**16. H2b non-directional, with a ±0.05 equivalence band.**
- *Alternative:* predict a sign.
- *Why:* three theories predict −, + and 0. The band was fixed before estimation, so a
  null cannot be claimed loosely.
- *Effect:* inconclusive (CI −0.112 to 0.074).

**17. Dispersion measured on 26 Oct 2026.**
- *Alternative:* a snapshot before the window.
- *Why:* Yahoo gives only the current snapshot.
- *Effect:* about two months after most windows, stated as a limitation.

**18. Matching (entropy balancing).**
- *Alternative:* propensity-score matching.
- *Why:* exact first-moment balance without discarding firms (Hainmueller 2012).
- *Effect:* cleaner countries 18–25% lower. Illustrative only: no development control,
  and it compares Europe and Japan with the US and China.

**19. Conditional tests C1–C3.**
- *Alternative:* none.
- *Why:* specified after the first main results (Deviation 2), so they are exploratory.
- *Effect:* C2 and C3 are significant and replicate on FY2025 data. Never claim them as
  hypothesis tests.

**20. Pre-registration.**
- `Docs/Anna's documents/Analysis plan.md` was committed before estimation.
- Deviations 1–3 are recorded with dates. Deviation 3 (TTM) was committed before any TTM
  regression ran (`3ce7116`).

**21. Yahoo Finance data and terms.**
- *Alternative:* a licensed database (Refinitiv, Bloomberg).
- *Why:* there was no access, and the design is the supervisor's.
- *Effect:* automated collection is against Yahoo's terms. Only aggregates are published.
  Stated in §3.5.

**22. AI use.**
- What it did:
  - code for stages 9–12
  - literature search and checking
  - draft text, which you revised
- Pavlo restructured stages 1–8.
- Declared in §2.4 (TalTech seminar slide 21). The facts are in `~/Thesis/drafts/source/ai_use_facts.md`.
