"""Country assignment, numeric hygiene and duplicate-firm detection.

Three repairs that must happen before any sample decision is taken. None of them
is a judgement call; each fixes a number that is currently wrong.

1. COUNTRY ASSIGNMENT (decision D0). A firm's country is Yahoo's `country` - the
   country of primary listing and operations - never the ISIN's legal domicile.
   ISIN domicile and Yahoo country disagree for 470 of the 9,666 firms that carry
   a Yahoo country (4.9%), and the disagreements are not random: 150 Chinese
   operating companies carry Cayman Islands ISINs, 48 Hong Kong firms carry
   Bermuda ISINs. (An earlier estimate of 436/145/47 was made before the
   duplicate and null-country repairs; `report()` prints the measured figures.)
   Keying the
   country-level merge on ISIN would hand those firms Cayman's and Bermuda's
   control-of-corruption scores. H1 and H2 are country-level hypotheses, so that
   is not a cosmetic error - and it would not surface as a failed join, missing
   data or an implausible coefficient. Every row stays populated.

   The merge therefore keys on ISO2 derived from Yahoo's country name via
   `mapping/country_key.csv`, which is version-controlled because it is part of
   the sample definition.

   Never merge on the country NAME. Yahoo and the World Bank disagree on eight
   names in this sample - `South Korea` vs `Korea, Rep.`, `Turkey` vs `Turkiye`,
   `Hong Kong` vs `Hong Kong SAR, China`, `Czech Republic` vs `Czechia` - which
   would silently drop 727 firms from three material markets. Nor fuzzy-match:
   `Turkey` fuzzy-matches `Turks and Caicos Islands`, which is in country_vars
   and would join cleanly.

2. NUMERIC HYGIENE. `trailingPE` contains 26 `inf` values, from firms reporting
   `trailingEps` of exactly 0.0. An inf survives a median, breaks a log
   transform, and propagates silently through winsorisation. Coerce to NaN on
   load, before any sign rule is applied.

3. DUPLICATE FIRMS. Nine Thai firms enter the sample twice, once as a foreign
   board share (`KBANK/F`, EQ.FSH) and once as an NVDR (`KBANK-R`, EQ.DRCPT).
   The two lines carry different ISINs, so ISIN dedup misses them, and different
   Yahoo symbols, so the duplicate-symbol check misses them - but identical
   shortName, marketCap, enterpriseValue and totalRevenue, because they are the
   same company. This is the project's standing lesson again: never judge a
   resolution by whether the row is populated.
"""
import numpy as np
import pandas as pd
import config
from markets import SUFFIX, OFFSHORE

KEY_FILE = config.MAPPING_DIR / "country_key.csv"

# Epoch-second fields from `.info`, and the readable column each becomes.
VINTAGE = {
    "lastFiscalYearEnd": "fiscal_year_end",
    "mostRecentQuarter": "ttm_quarter_end",
    "regularMarketTime": "price_time",
}

# Fields that must never carry inf. marketCap/trailingEps are included because
# they are the inputs to the ratio that produced the infs in the first place.
NUMERIC = ["marketCap", "enterpriseValue", "totalRevenue", "ebitda", "trailingEps",
           "trailingPE", "totalDebt", "totalCash", "revenueGrowth",
           "profitMargins", "returnOnAssets", "bookValue"]

COUNTRY_VARS = ["control_of_corruption", "gdp_per_capita_usd",
                "gdp_growth_pct", "inflation_cpi_pct"]


def load_key():
    k = pd.read_csv(KEY_FILE)
    assert k.yahoo_country.is_unique, "country_key.csv has a duplicate yahoo_country"
    assert k.iso2.notna().all(), "country_key.csv has a blank iso2"
    return dict(zip(k.yahoo_country, k.iso2))


def clean_numeric(df, cols=None):
    """inf/-inf -> NaN. Repair 2."""
    cols = [c for c in (cols or NUMERIC) if c in df.columns]
    n = 0
    for c in cols:
        s = pd.to_numeric(df[c], errors="coerce")
        bad = np.isinf(s)
        n += int(bad.sum())
        df[c] = s.mask(bad)
    return df, n


def attach_iso2(df, strict=True, fallback=True):
    """Yahoo country name -> iso2. Repair 1 / decision D0.

    strict=True asserts that every non-null country name is mapped, so a new
    country appearing in a future refresh fails loudly instead of joining to NaN.

    fallback=True fills a NULL Yahoo country from the ISIN, but only where the
    resolved symbol's exchange suffix corroborates it - a KR ISIN resolving on
    `.KQ` is unambiguously Korean, so refusing to say so loses a real firm for no
    gain. Offshore ISINs are never used as a fallback: they are the exact case D0
    exists to override, so a null country on a Cayman ISIN stays null.
    `country_src` records which rule supplied the value, so §2.1 can report it.
    """
    key = load_key()
    df["iso2"] = df["country"].map(key)
    df["country_src"] = np.where(df["iso2"].notna(), "yahoo", None)

    unmapped = sorted(set(df.loc[df["country"].notna() & df["iso2"].isna(),
                                 "country"].unique()))
    if strict and unmapped:
        raise AssertionError(
            f"{len(unmapped)} Yahoo country names missing from "
            f"{KEY_FILE.name}: {unmapped}")

    if fallback:
        need = df["iso2"].isna() & df["iso"].notna() & df["resolved_symbol"].notna()
        suf = ("." + df["resolved_symbol"].astype(str).str.rsplit(".", n=1).str[-1]
               ).where(df["resolved_symbol"].astype(str).str.contains(r"\.") , "")
        allowed = df["iso"].map(lambda i: SUFFIX.get(i, []))
        corroborated = pd.Series(
            [s in a for s, a in zip(suf, allowed)], index=df.index)
        ok = need & ~df["iso"].isin(OFFSHORE) & corroborated
        df.loc[ok, "iso2"] = df.loc[ok, "iso"]
        df.loc[ok, "country_src"] = "isin+suffix"
    return df, unmapped


def attach_vintage(df):
    """Epoch timestamps -> dates, plus how stale the financials are at the price.

    A multiple pairs a numerator observed at `price_time` with a denominator
    covering the twelve months to `ttm_quarter_end`. Yahoo occasionally serves a
    long-dead financial statement next to a live price - one Japanese holding
    carries FY2010 revenue against a September 2026 market cap - and that ratio
    measures nothing. `months_stale` exposes it so a cut-off can be chosen and
    justified rather than discovered later.
    """
    for src, dst in VINTAGE.items():
        df[dst] = pd.to_datetime(pd.to_numeric(df.get(src), errors="coerce"),
                                 unit="s", errors="coerce")
    df["months_stale"] = ((df["price_time"] - df["ttm_quarter_end"])
                          .dt.days / 30.44).round(1)
    return df


def attach_country_vars(df, country_vars=None):
    """Merge the World Bank predictors on iso2. Never on name, never on ISIN."""
    if country_vars is None:
        country_vars = pd.read_csv(config.OUTPUT_DIR / "country_vars.csv")
    cols = ["iso2", "country_wb", "region_wb", "income"] + \
           [c for c in COUNTRY_VARS if c in country_vars.columns]
    cv = country_vars[cols].drop_duplicates("iso2")
    assert "iso2" in df.columns, "call attach_iso2 first"
    return df.merge(cv, on="iso2", how="left")


def duplicate_firms(df):
    """Rows that are the same company twice. Repair 3.

    Identity = same shortName AND same enterpriseValue. Deliberately strict:
    shortName alone flags 63 groups, most of them legitimate dual-class or
    A/H share lines (Zillow A/C, Liberty Global A/B, Shanghai A/B), which are
    separate securities and a separate decision - not a defect to fix here.
    """
    d = df.copy()
    d["_firm"] = (d["shortName"].astype(str).str.strip().str.upper()
                  + "|" + d["enterpriseValue"].astype(str))
    counts = d["_firm"].value_counts()
    return d[d["_firm"].isin(counts[counts > 1].index)].sort_values(
        ["shortName", "ticker"])


def drop_nvdr_duplicates(df):
    """Of each Thai /F + -R pair, keep the foreign board line and drop the NVDR.

    PROVISIONAL, and it folds into open decision 5b (depositary receipts) rather
    than standing as its own rule: an NVDR is a depositary receipt, so if 5b
    excludes DRs generally these rows go anyway. Recorded as a parameter so the
    choice is reversible - it costs 9 firms and shrinks Thailand by ~8%.
    """
    dup = duplicate_firms(df)
    drop = dup.index[dup["ticker"].astype(str).str.endswith("-R")]
    return df.drop(index=drop), len(drop)


def attach_dv(df, basis=None):
    """The dependent-variable inputs, on the chosen basis, under one set of names.

    Every consumer reads `dv_ev`, `dv_sales`, `dv_ebitda`, `dv_pe` and never the
    raw Yahoo fields, so switching `config.BASIS` switches the whole pipeline.
      ttm     enterpriseValue / totalRevenue / ebitda / trailingPE  (step 4)
      annual  ev_q1 / revenue / ebitda / pe from annual_raw.csv     (step 15)
    `dv_vintage` is the end of the period the financials cover.
    """
    basis = basis or config.BASIS
    if basis == "ttm":
        df["dv_ev"] = pd.to_numeric(df["enterpriseValue"], errors="coerce")
        df["dv_sales"] = pd.to_numeric(df["totalRevenue"], errors="coerce")
        df["dv_ebitda"] = pd.to_numeric(df["ebitda"], errors="coerce")
        df["dv_pe"] = pd.to_numeric(df["trailingPE"], errors="coerce")
        df["dv_vintage"] = df.get("ttm_quarter_end")
    elif basis == "annual":
        p = config.OUTPUT_DIR / "annual_raw.csv"
        if not p.exists():
            raise FileNotFoundError(
                f"{p.name} missing - run 15_pull_annual.py, or set BASIS='ttm'")
        a = pd.read_csv(p, parse_dates=["fy_end"], low_memory=False)
        a = a.drop(columns=["isin"]).add_prefix("a_").rename(
            columns={"a_resolved_symbol": "resolved_symbol"})
        df = df.merge(a, on="resolved_symbol", how="left")
        # Firms failing step 15's revenue consistency check (a unit or currency
        # mismatch in Yahoo's statements) get no annual DVs at all.
        ok = df["a_consistent"].fillna(False).astype(bool)
        df["dv_ev"] = df["a_ev_q1"].where(ok)
        df["dv_sales"] = df["a_revenue"].where(ok)
        df["dv_ebitda"] = df["a_ebitda"].where(ok)
        df["dv_pe"] = df["a_pe"].where(ok)
        df["dv_vintage"] = df["a_fy_end"]
    else:
        raise ValueError(f"unknown basis {basis!r}")
    df["basis"] = basis
    return df


def usable(df, dv):
    """Positive numerator and denominator. A negative EV (net cash above market
    cap) makes an EV multiple uninterpretable even on positive sales."""
    if dv == "EV/Sales":
        return (df["dv_ev"] > 0) & (df["dv_sales"] > 0)
    if dv == "EV/EBITDA":
        return (df["dv_ev"] > 0) & (df["dv_ebitda"] > 0)
    if dv == "P/E":
        return df["dv_pe"] > 0
    raise ValueError(dv)


def repaired(df=None, vintage=True, country_vars=False, verbose=False, basis=None):
    """The canonical repair sequence. Every consumer of the cross-section calls
    this rather than re-deriving it.

    It exists because it was already re-derived twice, inconsistently: both
    `05_coverage.py` and `12_freeze.py` applied repair 2 (inf coercion) but not
    repair 3 (the nine NVDR duplicates), so the published coverage tables counted
    9,377 usable EV/Sales observations while `report()` counted 9,368. Nine firms
    is small enough to survive review and large enough to make two tables in the
    same thesis contradict each other.

    Returns (df, info). `info` carries the counts a table footnote has to state.
    """
    if df is None:
        df = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv", low_memory=False)
    info = {"rows_in": len(df)}

    df = df[df["resolved"] == True].copy()
    info["resolved"] = len(df)

    df, info["n_inf"] = clean_numeric(df)
    df, unmapped = attach_iso2(df)
    info["unmapped_countries"] = unmapped
    if country_vars:
        df = attach_country_vars(df)
    df, info["n_nvdr"] = drop_nvdr_duplicates(df)
    if vintage:
        df = attach_vintage(df)
    df = attach_dv(df, basis)
    info["basis"] = df["basis"].iat[0] if len(df) else (basis or config.BASIS)
    info["n_firms"] = len(df)

    if verbose:
        print(f"repaired [{info['basis']}]: {info['rows_in']} rows -> {info['resolved']} resolved "
              f"-> {info['n_firms']} firms "
              f"({info['n_inf']} inf coerced, {info['n_nvdr']} NVDR lines dropped)")
    return df, info


def report():
    """Verification pass. Every assertion here guards a defect that has already
    occurred once in this project."""
    raw = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv", low_memory=False)
    df = raw[raw["resolved"] == True].copy()
    print(f"resolved holdings: {len(df)}")

    df, n_inf = clean_numeric(df)
    print(f"\n[2] numeric hygiene: coerced {n_inf} inf values to NaN")
    assert not np.isinf(df[[c for c in NUMERIC if c in df]]
                        .select_dtypes("number")).any().any()
    print("    assert no inf/-inf in any ratio input          PASS")

    df, unmapped = attach_iso2(df, strict=False)
    named = df["country"].notna()
    print(f"\n[1] country key: {df['country'].nunique()} distinct Yahoo countries, "
          f"{int((~named).sum())} rows with null country")
    assert not unmapped, f"unmapped: {unmapped}"
    print("    assert every named country maps to an iso2     PASS")
    src = df["country_src"].value_counts(dropna=False)
    print(f"    country source: {dict(src)}")
    print(f"    still without a country: {int(df['iso2'].isna().sum())}")

    # How many firms does D0 reassign relative to the ISIN domicile?
    moved = df[named & df["iso"].notna() & (df["iso"] != df["iso2"])]
    print(f"    D0 reassigns {len(moved)} firms away from their ISIN domicile "
          f"({len(moved)/named.sum()*100:.1f}%)")
    top = moved.groupby(["iso", "iso2"]).size().sort_values(ascending=False).head(6)
    for (a, b), n in top.items():
        print(f"      {a} -> {b}  {n}")

    df = attach_country_vars(df)

    df, n_nvdr = drop_nvdr_duplicates(df)
    print(f"\n[3] duplicate firms: dropped {n_nvdr} NVDR lines")
    assert duplicate_firms(df).empty, "duplicate firms remain"
    print("    assert no (shortName, enterpriseValue) duplicates  PASS")

    df = attach_vintage(df)
    ok = (df["enterpriseValue"] > 0) & (df["totalRevenue"] > 0)
    est = df[ok]
    print(f"\n[4] vintage, on the EV/Sales estimation sample (n={len(est)}):")
    print(f"    price observed      : {est['price_time'].min():%Y-%m-%d} .. "
          f"{est['price_time'].max():%Y-%m-%d}")
    print(f"    TTM window ends     : median "
          f"{est['ttm_quarter_end'].median():%Y-%m-%d}, "
          f"{int((est['ttm_quarter_end'] < '2026-04-01').sum())} firms before 2026-04")
    for m in (12, 18, 24):
        n = int((est["months_stale"] > m).sum())
        print(f"    financials >{m:2d} months older than the price: {n:4d} firms")
    print(f"    missing price_time  : {int(est['price_time'].isna().sum())} firms "
          f"(vintage unknown, report as such)")

    # Covariate coverage on the estimation sample, not the whole universe.
    print(f"\ncovariate coverage on the EV/Sales estimation sample (n={len(est)}):")
    for v in COUNTRY_VARS:
        miss = est[est[v].isna()]
        by = miss.groupby("country").size().sort_values(ascending=False)
        print(f"  {v:24s} missing {len(miss):4d} firms, "
              f"{miss['iso2'].nunique():2d} countries: {dict(by.head(5))}")

    if (config.OUTPUT_DIR / "annual_raw.csv").exists():
        a = attach_dv(df.copy(), "annual")
        e = a[usable(a, "EV/Sales")]
        print(f"\n[5] annual basis (FY2025, Q1 2026 price), EV/Sales sample n={len(e)}:")
        print(f"    fiscal year ends    : {e['a_fy_end'].min():%Y-%m-%d} .. "
              f"{e['a_fy_end'].max():%Y-%m-%d}, "
              f"{int((e['a_fy_end'].dt.month == 12).sum())} in December")
        for dv in ("EV/Sales", "EV/EBITDA", "P/E"):
            print(f"    usable {dv:10s}   : {int(usable(a, dv).sum())}")
        print(f"    no FY2025 period    : {int(a['a_fy_end'].isna().sum())} firms")

    print("\nNOTE: assert every estimation-sample country has non-null covariates "
          "is NOT yet enforced -\n      it fails on Taiwan (decision D2) and the "
          "offshore micro-domiciles. Enable it in\n      08_sample.py once D1/D2 "
          "are settled.")
    return df


if __name__ == "__main__":
    report()
