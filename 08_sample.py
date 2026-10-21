"""Step 8 - the estimation samples, one per dependent variable.

Applies the sample decisions in SAMPLE_DEFINITION.md to the repaired cross-section
(`countrykey.repaired()`, never re-derived) and writes:

  output/analysis_sample.csv   one row per firm: identifiers, country, sector, the
                               DV inputs, winsorised log DVs, firm controls, country
                               variables, H2 measures, and `in::<DV>` flags
  output/exclusion_ledger.csv  long format (dv, step, rule, country, n_dropped): every
                               count in Chapter 2 sections 2.1-2.3 is readable off it
  output/sample_tables.xlsx    attrition per DV, descriptive statistics per estimation
                               sample, firms per country, D1 robustness slices

Exclusions run in a fixed order and each firm is charged to the first rule it
fails, so the ledger sums exactly to the attrition:

  1  listed_twice      the same company on two lines (A+H shares, ADRs, B shares).
                       Identity is the FY2025 statements - identical revenue, net
                       income and total assets - not the name: short names pair
                       different companies (SPG, TRS, YTL) and miss A+H pairs,
                       which carry different names on each exchange
  2  no_country        Yahoo country null and not recoverable (decision D0)
  3  dv_unusable       DV input missing, or non-positive EV or denominator (D3)
  4  financial / reit  EV multiples only (D4)
  5  no_sector         no sector dummy possible
  6  no_country_vars   corruption or macro variable missing; Taiwan sits here (D2)
  7  no_firm_controls  size, leverage, profitability or growth missing
  8  small_country     fewer than MIN_FIRMS_PER_COUNTRY firms left in the country
                       for this DV (D1, applied last, per DV)

Then, within each estimation sample: winsorise the multiple and the continuous
firm controls at 1/99, and take logs of the multiple (D3).

Usage: 08_sample.py
"""
import numpy as np
import pandas as pd
import config
import countrykey
from markets import SUFFIX, region_of_country_name

DVS = {"EV/Sales": ("dv_ev", "dv_sales"),
       "EV/EBITDA": ("dv_ev", "dv_ebitda"),
       "P/E": ("dv_pe", None)}
SLUG = {"EV/Sales": "ev_sales", "EV/EBITDA": "ev_ebitda", "P/E": "pe"}

# Firm controls (FY2025 statements, step 15). Size is log total assets in USD, so
# firms are comparable across reporting currencies. Not market cap: it is the
# numerator of P/E and most of EV, so it would correlate with every DV by
# construction.
CONTROLS = ["size", "leverage", "roa", "growth"]
CONTINUOUS = ["leverage", "roa", "growth"]          # winsorised with the DV
H2 = ["disclosure_index", "forecast_dispersion", "analyst_following"]


def _home(df):
    """Listed on an exchange in the firm's own country."""
    return pd.Series([str(s) in SUFFIX.get(c, [None]) if isinstance(c, str) else False
                      for s, c in zip(df.suffix_used.fillna(""), df.iso2)], index=df.index)


def listed_twice(df):
    """Index of the excess lines of companies that appear more than once.

    Kept line, in order of preference: listed on a home-country exchange (an
    A-share over its H-share, Infosys on NSE over its ADR); quoted in the
    currency it reports in; the larger Q1 market cap; then ticker, so the choice
    is deterministic. Firms without FY2025 statements cannot be matched this way
    and have no annual DVs in any case.
    """
    k = df.a_revenue.notna() & df.a_net_income.notna() & df.a_total_assets.notna()
    key = (df.a_revenue.round(0).astype(str) + "|" + df.a_net_income.round(0).astype(str)
           + "|" + df.a_total_assets.round(0).astype(str)).where(k)
    d = df.assign(_key=key, _home=_home(df),
                  _samecc=df.a_quote_ccy.map(lambda c: {"GBp": "GBP", "ZAc": "ZAR",
                                                        "ILA": "ILS", "KWF": "KWD"}.get(c, c))
                  == df.a_report_ccy)
    d = d[d._key.notna() & d._key.duplicated(keep=False)]
    d = d.sort_values(["_key", "_home", "_samecc", "a_mcap_q1", "ticker"],
                      ascending=[True, False, False, False, True])
    return d.index[d._key.duplicated(keep="first")], d._key.nunique()


def attach_predictors(df):
    """Firm controls, the World Bank country variables and the H2 measures."""
    # USD amounts: report-currency figure / (report units per USD, Q1 2026 mean).
    # Firms reporting in USD need no rate.
    p = config.OUTPUT_DIR / "usd_rates_q1.csv"
    if not p.exists():
        raise FileNotFoundError(f"{p.name} missing - run 08_sample.py --rates once")
    usd = pd.read_csv(p)
    rate = df.a_report_ccy.map(dict(zip(usd.ccy, usd.per_usd))).where(
        df.a_report_ccy != "USD", 1.0)
    df["mcap_usd"] = df.a_mcap_q1 / rate
    df["assets_usd"] = df.a_total_assets / rate
    df["size"] = np.log(df.assets_usd.where(df.assets_usd > 0))
    df["leverage"] = df.a_leverage
    df["roa"] = df.a_roa
    df["growth"] = df.a_revenue_growth

    disc = pd.read_csv(config.OUTPUT_DIR / "country_disclosure.csv")[["iso2", "disclosure_index"]]
    df = df.merge(disc.drop_duplicates("iso2"), on="iso2", how="left")
    op = pd.read_csv(config.OUTPUT_DIR / "opacity_firm.csv")[
        ["resolved_symbol", "forecast_dispersion", "analyst_following"]]
    df = df.merge(op.drop_duplicates("resolved_symbol"), on="resolved_symbol", how="left")
    if config.TAIWAN == "exclude":
        for c in countrykey.COUNTRY_VARS:
            df.loc[df.iso2 == "TW", c] = np.nan
    return df


def winsor(s, lo, hi):
    a, b = s.quantile([lo, hi])
    return s.clip(a, b)


def build():
    df, info = countrykey.repaired(country_vars=True, verbose=True)
    n0 = len(df)
    df["region"] = df.country.map(region_of_country_name)
    df.loc[df.region.eq("Other/Unmapped") | df.country.isna(), "region"] = df.region_isin
    df["is_financial"] = df.sector.astype(str).str.contains("Financial", na=False)
    df["is_reit"] = df.industry.astype(str).str.startswith("REIT")
    df = attach_predictors(df.reset_index(drop=True))
    assert len(df) == n0, "a predictor merge duplicated rows"

    dup_idx, n_groups = listed_twice(df)
    df["listed_twice_excess"] = df.index.isin(dup_idx)

    ledger, attrition = [], []
    for dv, (num, den) in DVS.items():
        alive = pd.Series(True, index=df.index)
        steps = [("listed_twice", df.listed_twice_excess),
                 ("no_country", df.iso2.isna()),
                 ("dv_unusable", ~countrykey.usable(df, dv).fillna(False))]
        if dv != "P/E":
            if "financials" in config.EV_EXCLUDE:
                steps.append(("financial", df.is_financial))
            if "reits" in config.EV_EXCLUDE:
                steps.append(("reit", df.is_reit))
        steps += [("no_sector", df.sector.isna()),
                  ("no_country_vars", df[countrykey.COUNTRY_VARS].isna().any(axis=1)),
                  ("no_firm_controls", df[CONTROLS].isna().any(axis=1))]
        row = {"dv": dv, "firms_in_cross_section": int(alive.sum())}
        why = pd.Series("", index=df.index)       # first rule each firm fails
        for i, (rule, bad) in enumerate(steps, 1):
            hit = alive & bad
            ledger += [{"dv": dv, "step": i, "rule": rule, "country": c, "n_dropped": n}
                       for c, n in df[hit].country.fillna("(none)").value_counts().items()]
            row[rule] = int(hit.sum())
            why[hit] = rule
            alive &= ~bad
        counts = df[alive].groupby("iso2").size()
        small = alive & df.iso2.isin(counts[counts < config.MIN_FIRMS_PER_COUNTRY].index)
        ledger += [{"dv": dv, "step": len(steps) + 1, "rule": "small_country",
                    "country": c, "n_dropped": n}
                   for c, n in df[small].country.value_counts().items()]
        row["small_country"] = int(small.sum())
        for m in config.ROBUST_MIN_FIRMS:
            keep = counts[counts >= m].index
            row[f"n_if_min{m}"] = int((alive & df.iso2.isin(keep)).sum())
            row[f"countries_if_min{m}"] = len(keep)
        why[small] = "small_country"
        alive &= ~small
        df[f"drop::{dv}"] = why
        row["estimation_sample"] = int(alive.sum())
        row["countries"] = int(df[alive].iso2.nunique())
        attrition.append(row)

        s = SLUG[dv]
        df[f"in::{dv}"] = alive
        raw = df[num] / df[den] if den else df[num]
        df[f"{s}_raw"] = raw.where(alive)
        lo, hi = config.WINSOR
        df[f"ln_{s}"] = np.log(winsor(raw[alive], lo, hi)).reindex(df.index)
        for c in CONTINUOUS:
            df[f"{c}_w::{s}"] = winsor(df.loc[alive, c], lo, hi).reindex(df.index)

        # The assertions that have each gone wrong once already in this project.
        est = df[alive]
        assert not np.isinf(est[[f"ln_{s}"] + CONTROLS].select_dtypes("number")).any().any()
        assert est.iso2.notna().all()
        assert est[countrykey.COUNTRY_VARS].notna().all().all()
        assert est.listed_twice_excess.sum() == 0
        dropped = sum(v for k, v in row.items() if k not in
                      ("dv", "firms_in_cross_section", "estimation_sample", "countries")
                      and not k.startswith(("n_if", "countries_if")))
        assert row["estimation_sample"] == row["firms_in_cross_section"] - dropped

    led = pd.DataFrame(ledger)
    att = pd.DataFrame(attrition).set_index("dv").T
    return df, info, led, att, n_groups


def descriptives(df):
    out = []
    for dv in DVS:
        s = SLUG[dv]
        est = df[df[f"in::{dv}"]]
        cols = {f"{dv} (raw)": est[f"{s}_raw"], f"ln {dv} (winsorised)": est[f"ln_{s}"],
                "size: ln total assets, USD": est["size"],
                "market cap, USD bn": est["mcap_usd"] / 1e9}
        cols.update({f"{c} (winsorised)": est[f"{c}_w::{s}"] for c in CONTINUOUS})
        cols.update({c: est[c] for c in countrykey.COUNTRY_VARS + H2})
        for name, x in cols.items():
            x = pd.to_numeric(x, errors="coerce")
            out.append({"sample": dv, "variable": name, "n": int(x.notna().sum()),
                        "mean": x.mean(), "sd": x.std(), "p1": x.quantile(.01),
                        "median": x.median(), "p99": x.quantile(.99)})
    return pd.DataFrame(out).round(4)


# Exclusion rules that lose a firm because a number is missing or unusable, as
# opposed to rules that exclude it by design. Only the first kind can bias the
# sample against the treatment variable, so only it enters the attrition test.
DATA_LOSS = {"dv_unusable", "no_sector", "no_firm_controls"}


def _group(why):
    return np.where(why == "", "retained",
                    np.where(why.isin(DATA_LOSS), "lost: missing data", "excluded by design"))


def retained_vs_lost(df):
    """D5 table 4: retained firms against lost ones, on everything observable for
    both. Size and region show who the sample under-represents; corruption shows
    whether the loss leans on the treatment variable."""
    rows = []
    for dv in DVS:
        g = _group(df[f"drop::{dv}"])
        for name in ("retained", "lost: missing data", "excluded by design"):
            x = df[g == name]
            rows.append({
                "sample": dv, "group": name, "n": len(x),
                "median market cap, USD bn": x.mcap_usd.median() / 1e9,
                "median total assets, USD bn": x.assets_usd.median() / 1e9,
                "% Emerging": (x.region == "Emerging").mean() * 100,
                "% North America": (x.region == "North America").mean() * 100,
                "% Japan": (x.region == "Japan").mean() * 100,
                "% Developed Europe": (x.region == "Developed Europe").mean() * 100,
                "mean control of corruption": x.control_of_corruption.mean(),
            })
    return pd.DataFrame(rows).round(3)


def attrition_test(df):
    """Is losing a firm to missing data related to the treatment variable?

    Per country, among firms not excluded by design: the share lost to missing
    data. Correlated across countries with control of corruption, in countries
    with at least MIN_FIRMS_PER_COUNTRY such firms. Also by World Bank income
    group, where the naive expectation (more loss in poorer countries) can be
    checked directly.
    """
    rows, by_income = [], []
    for dv in DVS:
        why = df[f"drop::{dv}"]
        elig = why.isin(DATA_LOSS | {""}) | (why == "small_country")
        d = df[elig].assign(lost=why[elig].isin(DATA_LOSS))
        c = d.groupby("iso2").agg(firms=("lost", "size"), loss=("lost", "mean"),
                                  corruption=("control_of_corruption", "first"))
        c = c[(c.firms >= config.MIN_FIRMS_PER_COUNTRY) & c.corruption.notna()]
        rows.append({"sample": dv, "countries": len(c),
                     "firms": int(c.firms.sum()),
                     "loss rate, median country": c.loss.median(),
                     "corr(control of corruption, loss rate)": c[["corruption", "loss"]].corr().iat[0, 1],
                     "rank corr": c[["corruption", "loss"]].corr("spearman").iat[0, 1]})
        inc = d.groupby("income").lost.agg(["size", "mean"]).rename(
            columns={"size": "firms", "mean": "loss rate"})
        inc.insert(0, "sample", dv)
        by_income.append(inc.reset_index())
    return pd.DataFrame(rows).round(3), pd.concat(by_income).round(3)


def country_table(df):
    """Appendix table: one row per country, sample sizes and country variables."""
    t = df.groupby("country").agg(
        iso2=("iso2", "first"), region=("region", "first"), income=("income", "first"),
        firms_in_cross_section=("iso2", "size"),
        **{f"n {dv}": (f"in::{dv}", "sum") for dv in DVS},
        control_of_corruption=("control_of_corruption", "first"),
        gdp_per_capita_usd=("gdp_per_capita_usd", "first"),
        gdp_growth_pct=("gdp_growth_pct", "first"),
        inflation_cpi_pct=("inflation_cpi_pct", "first"),
        disclosure_index=("disclosure_index", "first"))
    return t.sort_values("n EV/Sales", ascending=False).round(3)


def correlations(df, dv="EV/Sales"):
    """Firm-level Pearson correlations over one estimation sample, with the
    winsorised versions of the variables that enter the regression."""
    s = SLUG[dv]
    e = df[df[f"in::{dv}"]]
    x = pd.DataFrame({
        f"ln {dv}": e[f"ln_{s}"], "size": e["size"],
        "leverage": e[f"leverage_w::{s}"], "roa": e[f"roa_w::{s}"],
        "growth": e[f"growth_w::{s}"],
        "control of corruption": e.control_of_corruption,
        "ln GDP per capita": np.log(e.gdp_per_capita_usd),
        "GDP growth": e.gdp_growth_pct, "inflation": e.inflation_cpi_pct,
        "disclosure index": e.disclosure_index,
        "forecast dispersion": e.forecast_dispersion,
        "analyst following": e.analyst_following})
    return x.corr().round(3), x.notna().sum().rename("n")


def vifs(df):
    """VIFs of the firm-level specification (without sector dummies), per DV.
    Firm-weighted, unlike the country-level check in 14_discriminant.py: China is
    a quarter of each sample, so the country variables are more correlated across
    firms than across countries, and the regression sees the firm-level version."""
    import importlib
    vif = importlib.import_module("14_discriminant")._vif
    out = []
    for dv in DVS:
        s = SLUG[dv]
        e = df[df[f"in::{dv}"]]
        X = pd.DataFrame({
            "control of corruption": e.control_of_corruption,
            "disclosure index": e.disclosure_index,
            "ln GDP per capita": np.log(e.gdp_per_capita_usd),
            "GDP growth": e.gdp_growth_pct, "inflation": e.inflation_cpi_pct,
            "size": e["size"], "leverage": e[f"leverage_w::{s}"],
            "roa": e[f"roa_w::{s}"], "growth": e[f"growth_w::{s}"]})
        v = vif(X).set_index("variable").VIF.rename(dv)
        v["control of corruption, without ln GDP per capita"] = vif(
            X.drop(columns="ln GDP per capita")).set_index("variable").VIF[
            "control of corruption"]
        out.append(v)
    return pd.concat(out, axis=1)


def usd_rates():
    """Q1 2026 average report-currency units per USD, from the step-15 FX cache
    in either direction where the pair exists, else fetched once into it."""
    import importlib, sys
    s15 = importlib.import_module("15_pull_annual")
    a = pd.read_csv(config.OUTPUT_DIR / "annual_raw.csv", usecols=["report_ccy"])
    ccys = sorted(set(a.report_ccy.dropna()) - {"USD"})
    lo, hi = config.PRICE_WINDOW
    cached = lambda k: (config.PRICE_CACHE_DIR / f"{k}.json").exists()
    s15.fetch_fx({("USD", c) for c in ccys
                  if not cached(f"FX_USD{c}") and not cached(f"FX_{c}USD")},
                 offline="--offline" in sys.argv)
    def load(k):
        return s15.load_series(k) if cached(k) else pd.Series(dtype=float)

    rows = []
    for c in ccys:
        s, via = load(f"FX_USD{c}"), "direct"
        if s.empty:
            s = 1 / load(f"FX_{c}USD")
        if s.empty:
            # Yahoo carries no USD cross for some currencies (GEL). Go through a
            # cached third currency X: (c per X) / (USD per X).
            for f in sorted(config.PRICE_CACHE_DIR.glob(f"FX_???{c}.json")):
                x = f.stem[3:6]
                s = (load(f"FX_{x}{c}") / load(f"FX_{x}USD")).dropna()
                if not s.empty:
                    via = f"via {x}"
                    break
        m, n = s15._window_mean(s, lo, hi)
        rows.append({"ccy": c, "per_usd": m, "days": n, "source": via})
    r = pd.DataFrame(rows)
    # GEL has no rate on Yahoo in any direction; step 15 has no Q1 market cap for
    # the two firms reporting in it either, so they carry no DV regardless.
    for c in r.ccy[~r.per_usd.gt(0)]:
        print(f"  no USD rate for {c}: firms reporting in it get no size control")
    r[r.per_usd.gt(0)].to_csv(config.OUTPUT_DIR / "usd_rates_q1.csv", index=False)
    print(f"wrote usd_rates_q1.csv: {int(r.per_usd.gt(0).sum())} currencies")


def main():
    import sys
    if "--rates" in sys.argv:
        usd_rates()
        return
    df, info, led, att, n_groups = build()
    keep = ["ticker", "isin", "resolved_symbol", "shortName", "country", "iso2", "region",
            "sector", "industry", "is_financial", "is_reit", "listed_twice_excess",
            "a_fy_end", "a_report_ccy", "a_mcap_q1", "mcap_usd", "assets_usd", "dv_ev", "dv_sales",
            "dv_ebitda", "dv_pe"] + CONTROLS + countrykey.COUNTRY_VARS + H2
    extra = [c for c in df.columns if c.startswith(("in::", "drop::", "ln_"))
             or c.endswith("_raw") or "_w::" in c]
    df[keep + extra].to_csv(config.OUTPUT_DIR / "analysis_sample.csv", index=False)
    led.to_csv(config.OUTPUT_DIR / "exclusion_ledger.csv", index=False)

    per_country = pd.concat({dv: df[df[f"in::{dv}"]].groupby("country").size()
                             for dv in DVS}, axis=1).fillna(0).astype(int)
    per_country = per_country.sort_values("EV/Sales", ascending=False)
    desc = descriptives(df)
    rvl = retained_vs_lost(df)
    test, by_income = attrition_test(df)
    corr, corr_n = correlations(df)
    with pd.ExcelWriter(config.OUTPUT_DIR / "sample_tables.xlsx") as xl:
        att.to_excel(xl, sheet_name="01_attrition")
        desc.to_excel(xl, sheet_name="02_descriptives", index=False)
        per_country.to_excel(xl, sheet_name="03_firms_per_country")
        led.pivot_table(index="country", columns=["dv", "rule"], values="n_dropped",
                        aggfunc="sum", fill_value=0).to_excel(xl, sheet_name="04_ledger_pivot")
        rvl.to_excel(xl, sheet_name="05_retained_vs_lost", index=False)
        test.to_excel(xl, sheet_name="06_attrition_test", index=False)
        by_income.to_excel(xl, sheet_name="06_attrition_test", index=False,
                           startrow=len(test) + 3)
        country_table(df).to_excel(xl, sheet_name="07_country_table")
        corr.to_excel(xl, sheet_name="08_correlations_EV_Sales")
        corr_n.to_frame().T.to_excel(xl, sheet_name="08_correlations_EV_Sales",
                                     startrow=len(corr) + 3)
        vifs(df).to_excel(xl, sheet_name="09_vif_firm_level")

    print(f"\nlisted twice: {n_groups} companies on two lines -> "
          f"{int(df.listed_twice_excess.sum())} excess lines dropped")
    print(f"Taiwan: {config.TAIWAN} (PROPOSED, decision D2)\n")
    print(att.to_string())
    print("\n" + desc[desc.variable.str.startswith(("ln ", "size"))].to_string(index=False))
    print("\nretained vs lost:\n" + rvl.to_string(index=False))
    print("\nattrition test:\n" + test.to_string(index=False))
    print("\n" + by_income.to_string(index=False))
    print("\ncorrelations, EV/Sales sample:\n" + corr.to_string())
    print(f"\nwrote analysis_sample.csv, exclusion_ledger.csv, sample_tables.xlsx")


if __name__ == "__main__":
    main()
