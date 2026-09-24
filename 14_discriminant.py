"""Step 14 - country-level disclosure variables, and the discriminant-validity test.

Gate G2 from A3_PLAN.md. Pavlo's design requires corruption and information
opacity as SEPARATE constructs with separate hypotheses. A disclosure measure that
correlates ~0.9 with control of corruption cannot support that, however good its
coverage: the regression could not attribute anything to one rather than the other,
and the two-hypothesis architecture would collapse into one finding about
"institutional quality" (WRITING_PLAN.md 3.6).

Thresholds, fixed BEFORE measuring so this is a test and not a rationalisation:
  |r| < 0.80   proceed as designed
  0.80 - 0.90  proceed only with the horse-race/orthogonalisation plan in 2.4
  |r| > 0.90   the country-level route has failed; the firm-level measure is primary

RETIRED CODES - verified against the API on 2026-09-24, not assumed:
  IC.BUS.DISC.XQ  "The indicator was not found. It may have been deleted."
  IC.CRD.INFO.XQ  same
  IC.BUS.DFRN.XQ  same
IC.BUS.DISC.XQ is the code most older papers cite for extent of disclosure. It no
longer exists. The live replacements are the PROT.MINOR.INV.* family below, whose
last observation is 2019 - Doing Business was discontinued in 2021.

Usage: 14_discriminant.py [--refresh]
"""
import sys
import time
import warnings
import numpy as np
import pandas as pd
import requests
import config
import countrykey

warnings.filterwarnings("ignore")

BASE = "https://api.worldbank.org/v2"
WINDOW = "2005:2025"
OUT = config.OUTPUT_DIR / "country_disclosure.csv"

INDICATORS = {
    "disclosure_index":      "PROT.MINOR.INV.EXT.BUS.DISC.010.XD",
    "corp_transparency":     "PROT.MINOR.INV.EXT.CORP.TRANP.XD.0010.DB1519",
    "ownership_control":     "PROT.MINOR.INV.EXT.OWNR.CONT.XD.0100.DB1519",
    "minority_protection":   "PROT.MINOR.INV.STRENG.MIN.INV.PROT.XD.010.DB0614",
}


def fetch(code):
    """One row per (iso3, year, reporting unit). `name` is kept deliberately.

    The Doing Business series carry SUB-NATIONAL records under the parent country's
    iso3 code: the United States appears three times per year as `New York` (7.0),
    `United States` (7.4) and `Los Angeles` (8.0); China appears as `Beijing`,
    `Shanghai` and `China`. Eleven countries have such rows. Dropping `name` and
    taking whichever row happens to come last makes the value depend on API row
    order - and it already did: the stored US row carried the national
    disclosure_index (7.4) next to New York's corp_transparency (5.0),
    ownership_control (3.0) and minority_protection (35.0). Keep the name so the
    national record can be selected on purpose.
    """
    r = requests.get(f"{BASE}/country/all/indicator/{code}",
                     params={"format": "json", "per_page": 20000, "date": WINDOW},
                     timeout=120)
    j = r.json()
    if not (isinstance(j, list) and len(j) == 2 and j[1]):
        raise RuntimeError(f"{code}: no data - retired?")
    return pd.DataFrame([
        {"iso3": d["countryiso3code"], "name": d["country"]["value"],
         "year": int(d["date"]), "value": d["value"]}
        for d in j[1] if d["value"] is not None and d["countryiso3code"]])


def national_only(df, name_by_iso3):
    """Keep the country-level record, never a city.

    The national row is the one whose reporting-unit name is the World Bank's own
    name for that country. Where a country has only one row the name is irrelevant
    and it is kept as-is. Asserts one row per (iso3, year) afterwards, so a new
    sub-national unit in a future refresh fails loudly instead of silently
    reintroducing the defect.
    """
    want = df["iso3"].map(name_by_iso3)
    keep = want.isna() | want.eq(df["name"])
    n_single = df.groupby(["iso3", "year"])["value"].transform("size").eq(1)
    out = df[keep | n_single].copy()
    dup = out.groupby(["iso3", "year"]).size()
    bad = dup[dup > 1]
    assert bad.empty, f"still multiple rows for {list(bad.index)[:5]}"
    return out


def build():
    cv = pd.read_csv(config.OUTPUT_DIR / "country_vars.csv")
    out = cv[["iso2", "iso3", "country_wb", "income"]].drop_duplicates("iso2")
    name_by_iso3 = dict(zip(cv["iso3"], cv["country_wb"]))
    for name, code in INDICATORS.items():
        df = national_only(fetch(code), name_by_iso3)
        df = (df.drop(columns="name").sort_values("year")
                .groupby("iso3", as_index=False).last())
        df.columns = ["iso3", f"{name}_year", name]
        out = out.merge(df[["iso3", name, f"{name}_year"]], on="iso3", how="left")
        yrs = out[f"{name}_year"].dropna().astype(int).value_counts().to_dict()
        print(f"  {name:22s} {code:46s} "
              f"{out[name].notna().sum():3d} countries, years {yrs}")
        time.sleep(0.4)
    out.to_csv(OUT, index=False)
    print(f"\nwrote {OUT}")
    return out


def sample_panel(disc):
    """Country-level panel over the estimation sample, with firm weights."""
    raw = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv", low_memory=False)
    res = raw[raw["resolved"] == True].copy()
    res, _ = countrykey.clean_numeric(res)
    res, _ = countrykey.attach_iso2(res, strict=False)
    res, _ = countrykey.drop_nvdr_duplicates(res)
    res = res[(res["enterpriseValue"] > 0) & (res["totalRevenue"] > 0)]

    firm = pd.read_csv(config.OUTPUT_DIR / "opacity_firm.csv", low_memory=False)
    agg = firm.groupby("iso2").agg(
        mean_analyst=("analyst_following", "mean"),
        mean_dispersion=("forecast_dispersion", "mean"),
        mean_inst=("inst_ownership", "mean"))

    cv = pd.read_csv(config.OUTPUT_DIR / "country_vars.csv")
    p = (res.groupby("iso2").size().rename("firms").to_frame()
         .join(cv.set_index("iso2")[["control_of_corruption", "gdp_per_capita_usd",
                                     "gdp_growth_pct", "inflation_cpi_pct"]])
         .join(disc.set_index("iso2")[list(INDICATORS)])
         .join(agg))
    p["log_gdp_pc"] = np.log(p["gdp_per_capita_usd"])
    return p


def _vif(X):
    X = X.dropna()
    cols, out = list(X.columns), []
    for i, c in enumerate(cols):
        y = X[c].values
        Z = np.column_stack([np.ones(len(X))] +
                            [X[o].values for o in cols if o != c])
        beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
        resid = y - Z @ beta
        ss_res, ss_tot = (resid ** 2).sum(), ((y - y.mean()) ** 2).sum()
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
        out.append({"variable": c, "VIF": round(1 / (1 - r2), 2) if r2 < 1 else np.inf})
    return pd.DataFrame(out)


def report(p):
    d1 = p[p.firms >= 20]
    print("\n" + "=" * 78)
    print(f"DISCRIMINANT VALIDITY - countries with >=20 firms (n={len(d1)}, "
          f"{int(d1.firms.sum())} firms)")
    print("=" * 78)

    cols = ["control_of_corruption", "log_gdp_pc"] + list(INDICATORS) + \
           ["mean_analyst", "mean_dispersion", "mean_inst"]
    cols = [c for c in cols if c in d1.columns]
    C = d1[cols].corr()
    pd.set_option("display.width", 230)
    print("\nunweighted correlation matrix:")
    print(C.round(3).to_string())

    print("\n" + "-" * 78)
    print("GATE G2 - each candidate against control_of_corruption")
    print("-" * 78)
    verdicts = []
    for c in list(INDICATORS) + ["mean_analyst", "mean_dispersion", "mean_inst"]:
        if c not in d1.columns:
            continue
        sub = d1[[c, "control_of_corruption"]].dropna()
        r = sub[c].corr(sub["control_of_corruption"]) if len(sub) > 2 else np.nan
        rg = (d1[[c, "log_gdp_pc"]].dropna().corr().iloc[0, 1]
              if d1[c].notna().sum() > 2 else np.nan)
        if np.isnan(r):
            v = "no data"
        elif abs(r) < 0.80:
            v = "PASS"
        elif abs(r) <= 0.90:
            v = "CONDITIONAL"
        else:
            v = "FAIL"
        verdicts.append({"candidate": c, "n_countries": int(sub[c].notna().sum()),
                         "r_corruption": round(float(r), 3) if not np.isnan(r) else None,
                         "r_log_gdp_pc": round(float(rg), 3) if not np.isnan(rg) else None,
                         "G2": v})
    v = pd.DataFrame(verdicts)
    print(v.to_string(index=False))

    # G2 only asks whether a candidate is distinct from CORRUPTION. It cannot see
    # two candidates that are the same instrument as each other, so it returns
    # PASS for both `disclosure_index` and `minority_protection` even though they
    # correlate at 0.80 and come from the same World Bank survey. That pair was
    # caught by hand; on the next data refresh it would not be. Hence G2b.
    print("\n" + "-" * 78)
    print("GATE G2b - candidates against EACH OTHER (redundancy, not discriminance)")
    print("-" * 78)
    cand = [c for c in list(INDICATORS) + ["mean_analyst", "mean_dispersion",
                                           "mean_inst"] if c in d1.columns]
    redundant = []
    for i, a in enumerate(cand):
        for b in cand[i + 1:]:
            sub = d1[[a, b]].dropna()
            if len(sub) <= 2:
                continue
            r = float(sub[a].corr(sub[b]))
            if abs(r) >= 0.80:
                redundant.append({"a": a, "b": b, "r": round(r, 3),
                                  "verdict": "REDUNDANT - pick one"})
    if redundant:
        print(pd.DataFrame(redundant).to_string(index=False))
        print("\nUse at most one of each pair. Two measures of the same construct "
              "inflate\nthe apparent breadth of the country controls without adding "
              "information.")
    else:
        print("no candidate pair reaches |r| >= 0.80")

    print("\n" + "-" * 78)
    print("VIF for the intended country-level specification")
    print("-" * 78)
    spec = ["control_of_corruption", "disclosure_index", "log_gdp_pc",
            "gdp_growth_pct", "inflation_cpi_pct"]
    spec = [c for c in spec if c in d1.columns]
    print(_vif(d1[spec]).to_string(index=False))
    print("\n(rule of thumb: VIF > 10 is a collinearity problem, > 5 worth noting)")
    return v


if __name__ == "__main__":
    disc = build() if ("--refresh" in sys.argv or not OUT.exists()) \
        else pd.read_csv(OUT)
    report(sample_panel(disc))
