"""Step 13 - firm-level information-environment measures for H2.

Built from the cached Yahoo responses already on disk - no new pull, no external
source, no licence. Three candidate proxies, all standard in the information-risk
literature (analyst following; forecast dispersion; institutional ownership):

  analyst_following    numberOfAnalystOpinions
  forecast_dispersion  (targetHighPrice - targetLowPrice) / targetMeanPrice
  inst_ownership       heldPercentInstitutions

Why firm-level at all. The project's biggest design risk is that country-level
corruption and country-level disclosure indices load on the same development
factor, so H1 and H2 may not be empirically separable. That
risk is a property of using two COUNTRY-level measures. A firm-level proxy has
within-country variation, which no country index can have, so H2 can be tested
with country fixed effects absorbing everything H1 is about.

`auditRisk` is deliberately NOT used. It looks ideal and is unusable: coverage is
98.9% Canada, 97.4% US, 89.6% UK but 0.0% India, 0.0% Turkey, 0.3% South Korea,
1.7% Taiwan, 7.5% China. Missingness is aligned with the treatment variable, so
any estimate would be identified off Anglophone developed markets and generalised
to exactly the countries with no data. `--diagnose` prints the coverage table.

Usage: 13_opacity.py [--diagnose]
"""
import json
import sys
import numpy as np
import pandas as pd
import config
import countrykey

FIELDS = ["numberOfAnalystOpinions", "targetHighPrice", "targetLowPrice",
          "targetMeanPrice", "heldPercentInstitutions", "heldPercentInsiders",
          "floatShares", "auditRisk"]


def _cache_path(sym):
    return config.CACHE_DIR / f"{str(sym).replace('/', '_')}.json"


def extract():
    """Pull the information-environment fields out of the cache, offline."""
    raw = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv", low_memory=False)
    res = raw[raw["resolved"] == True].copy()
    rows = []
    for sym in res["resolved_symbol"]:
        try:
            d = json.loads(_cache_path(sym).read_text())
        except Exception:
            d = {}
        rec = {"resolved_symbol": sym}
        rec.update({f: d.get(f) for f in FIELDS})
        rows.append(rec)
    return res.merge(pd.DataFrame(rows), on="resolved_symbol", how="left")


def prepare(df):
    """Sample restriction, country key, and the derived proxies."""
    df, _ = countrykey.clean_numeric(df)
    df, _ = countrykey.clean_numeric(df, FIELDS)
    df, _ = countrykey.attach_iso2(df, strict=False)
    df = countrykey.attach_vintage(df)
    df, _ = countrykey.drop_nvdr_duplicates(df)
    df = countrykey.attach_dv(df)
    df = df[countrykey.usable(df, "EV/Sales")].copy()

    df["analyst_following"] = df["numberOfAnalystOpinions"]
    disp_ok = (df["targetMeanPrice"] > 0) & df["targetHighPrice"].notna() \
        & df["targetLowPrice"].notna()
    df["forecast_dispersion"] = np.where(
        disp_ok,
        (df["targetHighPrice"] - df["targetLowPrice"]) / df["targetMeanPrice"],
        np.nan)
    df["inst_ownership"] = df["heldPercentInstitutions"]
    df["log_assets_proxy"] = np.log(df["marketCap"].where(df["marketCap"] > 0))
    return df


def diagnose(df):
    """Is a missing analyst count a zero, or a gap? The whole measure turns on it."""
    print("=" * 78)
    print("MISSINGNESS DIAGNOSIS - analyst coverage")
    print("=" * 78)
    n = len(df)
    a_miss = df["analyst_following"].isna()
    t_miss = df["targetMeanPrice"].isna()
    print(f"\nestimation sample n = {n}")
    print("\n[1] do the analyst count and the price target go missing together?")
    print(pd.crosstab(a_miss.rename("analyst_following missing"),
                      t_miss.rename("targetMeanPrice missing")).to_string())
    both = int((a_miss & t_miss).sum())
    only_a = int((a_miss & ~t_miss).sum())
    only_t = int((~a_miss & t_miss).sum())
    print(f"\n    both missing      {both:5d}  <- consistent with genuine no-coverage")
    print(f"    only count missing{only_a:5d}  <- a data gap, not no-coverage")
    print(f"    only target missing{only_t:4d}")

    print("\n[2] within well-covered countries, does missingness track firm size?")
    print("    (if small firms go missing even where Yahoo covers the market,")
    print("     missing behaves like real no-coverage and a zero-fill is defensible)")
    rows = []
    for iso in ["US", "JP", "GB", "AU", "CA", "IN", "CN", "KR", "TW", "TR"]:
        s = df[df["iso2"] == iso]
        if len(s) < 30:
            continue
        m = s["analyst_following"].isna()
        if m.sum() == 0 or (~m).sum() == 0:
            rows.append({"iso2": iso, "n": len(s), "pct_missing": round(m.mean()*100, 1),
                         "med_mcap_missing": np.nan, "med_mcap_present": np.nan,
                         "ratio": np.nan})
            continue
        rows.append({
            "iso2": iso, "n": len(s), "pct_missing": round(m.mean() * 100, 1),
            "med_mcap_missing": s.loc[m, "marketCap"].median(),
            "med_mcap_present": s.loc[~m, "marketCap"].median(),
            "ratio": round(s.loc[m, "marketCap"].median()
                           / s.loc[~m, "marketCap"].median(), 3)})
    t = pd.DataFrame(rows)
    print()
    print(t.to_string(index=False))
    print("\n    ratio < 1 means the firms with no analyst coverage are SMALLER,")
    print("    which is what genuine no-coverage looks like.")

    print("\n[3] country-level missingness vs corruption - is the gap the treatment?")
    cv = pd.read_csv(config.OUTPUT_DIR / "country_vars.csv")
    g = df.groupby("iso2").agg(n=("analyst_following", "size"),
                               miss=("analyst_following", lambda x: x.isna().mean()),
                               disp_miss=("forecast_dispersion",
                                          lambda x: x.isna().mean()))
    g = g[g.n >= 20].join(cv.set_index("iso2")[["control_of_corruption"]])
    gg = g.dropna(subset=["control_of_corruption"])
    print(f"    countries with >=20 firms: {len(g)}  (corruption known for {len(gg)})")
    print(f"    corr(corruption, analyst-missing rate)   = "
          f"{gg['control_of_corruption'].corr(gg['miss']):.3f}")
    print(f"    corr(corruption, dispersion-missing rate)= "
          f"{gg['control_of_corruption'].corr(gg['disp_miss']):.3f}")
    print("\n    worst-covered countries:")
    print(g.sort_values("miss", ascending=False).head(8).round(3).to_string())

    print("\n[4] coverage of the three proxies")
    for c in ["analyst_following", "forecast_dispersion", "inst_ownership"]:
        print(f"    {c:22s} {df[c].notna().mean()*100:5.1f}%  "
              f"non-null {int(df[c].notna().sum())}")
    return df


def variance_decomposition(df):
    """Within- vs between-country variation. The evidence that H2 is separable."""
    print("\n" + "=" * 78)
    print("WITHIN vs BETWEEN COUNTRY VARIATION")
    print("=" * 78)
    print("\nA country-level index has ZERO within-country variation by construction.")
    print("A high within share is what makes H2 separable from H1.\n")
    rows = []
    for c in ["analyst_following", "forecast_dispersion", "inst_ownership"]:
        s = df[["iso2", c]].dropna()
        s = s[s["iso2"].isin(s["iso2"].value_counts()[lambda x: x >= 20].index)]
        grand = s[c].mean()
        gm = s.groupby("iso2")[c].transform("mean")
        ss_tot = ((s[c] - grand) ** 2).sum()
        ss_between = ((gm - grand) ** 2).sum()
        rows.append({"measure": c, "n": len(s),
                     "countries": s["iso2"].nunique(),
                     "between_share": round(ss_between / ss_tot, 3),
                     "within_share": round(1 - ss_between / ss_tot, 3)})
    print(pd.DataFrame(rows).to_string(index=False))
    return rows


def main():
    df = prepare(extract())
    if "--diagnose" in sys.argv:
        diagnose(df)
        variance_decomposition(df)
        return df
    out = config.OUTPUT_DIR / "opacity_firm.csv"
    keep = ["ticker", "isin", "resolved_symbol", "shortName", "country", "iso2",
            "country_src", "sector", "marketCap", "enterpriseValue", "totalRevenue",
            "analyst_following", "forecast_dispersion", "inst_ownership",
            "months_stale", "basis", "dv_vintage"]
    df[[c for c in keep if c in df.columns]].to_csv(out, index=False)
    print(f"wrote {out} - {len(df)} firms")
    return df


if __name__ == "__main__":
    main()
