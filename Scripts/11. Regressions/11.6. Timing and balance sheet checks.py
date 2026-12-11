"""
11.6. Timing and balance sheet checks: the three questions of the pre-defence that
need numbers (Analysis plan, Deviation 4).

What it does
    Later window.  The committee asked whether prices may precede the publication
        of the results. For the sample firms with twelve months to June 2026 the
        market value is moved from the July-August average to the average of
        1 September to 26 October 2026: market cap x (average close later / average
        close July-August) x the same ratio of exchange rates where the price and
        statement currencies differ. Both averages come from the same download
        (11.5), so later splits cancel. Debt, cash and the twelve-month figures
        stay. Safeguard: the downloaded July-August average must agree with the
        saved one of step 8.5 within MAX_DIFF, or differ by a whole split factor.

    Latest balance sheet.  Firms without a balance sheet at the end of the twelve
        months use the latest one dated up to MAX_AGE_DAYS earlier: shares, debt,
        cash and assets. A share count more than 25% away from Yahoo's own count is
        not used (step 8.4). Size, leverage and ROA use those assets. The final
        sample is then rebuilt with the rules of step 10.1 and winsorised again.

    September dispersion.  M5 with the analyst targets collected on 22-23 September
        2026, and how closely they agree with those of 26 October.

    Every check re-estimates H1 (M3), H2a (M4) and H2b (M5) with the inference of
    step 11.1, including the wild cluster bootstrap.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx
    Output/10. Estimation sample/10.1. Sample rules.xlsx, 10.2. Winsorise and transform.xlsx
    Input/10. Estimation sample/Sample rules.xlsx
    Output/7. Country and FX/7.2. Exchange rates.xlsx
    Output/8. TTM sample/8.1. Number of shares check.xlsx, 8.5. Price.xlsx
    Output/11. Regressions/11.5. Later prices and balance sheets/
    Output/0. Archive/opacity_firm.csv        (analyst targets of 22-23 September 2026)

Produces:
    Output/11. Regressions/11.6. Timing and balance sheet checks.xlsx
        01_results     check x hypothesis x ratio: coef, se, p, bootstrap p, CI, n
        02_prices      how the two windows compare, firms used and left out
        03_balance     firms added by the latest-balance-sheet rule, by country and age
        04_dispersion  agreement of the two snapshots
        05_country_variables  all country variables of M2 and M3 in the final sample and the checks
    Output/11. Regressions/11.6. Timing and balance sheet checks raw.txt
    Output/11. Regressions/11.6. Timing and balance sheet checks log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.6. Timing and balance sheet checks.py"
"""

import glob
import json
import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrices

warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FIRM_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
FLAGS_XLSX = "Output/10. Estimation sample/10.1. Sample rules.xlsx"
SAMPLE_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
RULES_IN = "Input/10. Estimation sample/Sample rules.xlsx"
FX_XLSX = "Output/7. Country and FX/7.2. Exchange rates.xlsx"
SHARES_XLSX = "Output/8. TTM sample/8.1. Number of shares check.xlsx"
PRICE_XLSX = "Output/8. TTM sample/8.5. Price.xlsx"
RAW_DIR = "Output/11. Regressions/11.5. Later prices and balance sheets"
SEPT_CSV = "Output/0. Archive/opacity_firm.csv"
OUT_DIR = "Output/11. Regressions"
OUT_XLSX = f"{OUT_DIR}/11.6. Timing and balance sheet checks.xlsx"
OUT_RAW = f"{OUT_DIR}/11.6. Timing and balance sheet checks raw.txt"
OUT_LOG = f"{OUT_DIR}/11.6. Timing and balance sheet checks log.txt"

RATIOS = {"ev_sales": ("EV/Sales", "EV_Sales"), "ev_ebitda": ("EV/EBITDA", "EV_EBITDA"), "pe": ("P/E", "PE")}
FIRST, LATER = ("2026-07-01", "2026-08-31"), ("2026-09-01", "2026-10-26")
MIN_DAYS = 10              # as in 8.5
MAX_DIFF = 0.02            # downloaded vs saved July-August average
STALE_SHARE = 0.5          # as in 8.5: more than half the days without trading
MAX_AGE_DAYS = 184         # balance sheet at most six months older than the twelve months' end
MAX_SHARE_DIFF = 0.25      # as in 8.4
DEBT, ASSETS = ["Total Debt"], ["Total Assets"]
CASH = ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"]
SHARES = ["Ordinary Shares Number", "Share Issued"]
SEED, DRAWS, CLUSTER = 20261116, 9999, "iso3"
WINSORISED = ["size", "leverage", "roa", "growth"]
TIMING = ["end_2026_05", "end_2026_07", "end_2026_08", "rebuilt"]
FIRM = "size + leverage + roa + growth + C(sector)"
MACRO = "corruption_avg5 + growth_avg5 + inflation_avg5 + ln_gdppc_avg5"
TESTS = {"H1": (f"{FIRM} + {MACRO}", "corruption_avg5", "M3"),
         "H2a": (f"{FIRM} + {MACRO} + disclosure_last", "disclosure_last", "M4"),
         "H2b": (f"{FIRM} + ln_analysts + ln_dispersion + C(iso3)", "ln_dispersion", "M5")}

# ---------------------------------------------------------------------------
log_lines, raw = [], []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def pick(values, names):
    for n in names:
        if values.get(n) is not None:
            return float(values[n])
    return np.nan


def clip(s, q):
    return s.clip(s.quantile(q), s.quantile(1 - q))


def wild_cluster_p(y, X, codes, term):
    """Restricted wild cluster bootstrap, Rademacher weights: the code of step 11.1."""
    Xv, yv = X.values, y.values.ravel()
    j, (n, k), G = list(X.columns).index(term), Xv.shape, codes.max() + 1
    XtX_inv = np.linalg.pinv(Xv.T @ Xv)
    Xr = np.delete(Xv, j, axis=1)
    yr = Xr @ np.linalg.lstsq(Xr, yv, rcond=None)[0]
    ur, c = yv - yr, G / (G - 1) * (n - 1) / (n - k)

    def t_stat(beta, scores):
        V = c * XtX_inv @ (scores.T @ scores) @ XtX_inv
        return beta[j] / np.sqrt(V[j, j])

    b = XtX_inv @ Xv.T @ yv
    u = yv - Xv @ b
    t_obs = t_stat(b, np.vstack([Xv[codes == g].T @ u[codes == g] for g in range(G)]))
    Xyr = np.vstack([Xv[codes == g].T @ yr[codes == g] for g in range(G)])
    Xur = np.vstack([Xv[codes == g].T @ ur[codes == g] for g in range(G)])
    XX = np.stack([Xv[codes == g].T @ Xv[codes == g] for g in range(G)])
    b0, a = XtX_inv @ Xyr.sum(axis=0), Xur @ XtX_inv.T
    rng, t_star = np.random.default_rng(SEED), np.empty(DRAWS)
    for r in range(DRAWS):
        w = rng.choice((-1.0, 1.0), size=G)
        beta = b0 + w @ a
        t_star[r] = t_stat(beta, Xyr + w[:, None] * Xur - np.einsum("gij,j->gi", XX, beta))
    return float(np.mean(np.abs(t_star) >= abs(t_obs)))


def run(check, label, d, only=None):
    rows = []
    for h, (rhs, term, model) in TESTS.items():
        if only and h not in only:
            continue
        s = d if h != "H2b" else d[d["ln_dispersion"].notna()]
        f = "ln_dv ~ " + rhs + "".join(f" + {t}" for t in TIMING if s[t].nunique() > 1)
        y, X = dmatrices(f, s, return_type="dataframe")
        codes = pd.factorize(s.loc[y.index, CLUSTER])[0]
        res = smf.ols(f, s.loc[y.index]).fit(cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
        raw.append(f"{'=' * 78}\nCHECK {check} | {label} | {h} ({model})\n{'=' * 78}\n{res.summary()}\n")
        ci = res.conf_int()
        rows.append({"check": check, "hypothesis": h, "dv": label, "model": model, "coef": res.params[term],
                     "se": res.bse[term], "p": res.pvalues[term], "p_wcb": wild_cluster_p(y, X, codes, term),
                     "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1], "n": int(res.nobs),
                     "clusters": int(codes.max() + 1)})
    return rows


def later_window(s, q):
    """Factor by which the market value of each June firm changes between the two windows."""
    d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{RAW_DIR}/prices/*.csv"))], ignore_index=True)
    d["date"] = d["date"].astype(str).str[:10]
    d = d[d["close"] > 0].drop_duplicates(["symbol", "date"])

    def window(lo, hi, name):
        g = d[d["date"].between(lo, hi)].groupby("symbol")
        return pd.DataFrame({f"avg_{name}": g["close"].mean(), f"days_{name}": g["close"].size(),
                             f"zero_{name}": g["volume"].apply(lambda v: (v == 0).mean())})

    w = window(*FIRST, "first").join(window(*LATER, "later"), how="outer")
    price = pd.read_excel(PRICE_XLSX, sheet_name="Firms").set_index("symbol")
    rates = pd.read_excel(FX_XLSX, sheet_name="Rates")
    rates["date"] = rates["date"].astype(str).str[:10]
    rates = rates.set_index("date")
    rates["USD"] = 1.0
    fx = {k: rates.loc[(rates.index >= lo) & (rates.index <= hi)].mean() for k, (lo, hi) in
          (("first", FIRST), ("later", LATER))}

    june = s[(s["end_2026_05"] == 0) & (s["end_2026_07"] == 0) & (s["end_2026_08"] == 0)].copy()
    t = june[["symbol", "price_currency", "statement_currency"]].merge(w, left_on="symbol", right_index=True, how="left")
    t["saved"] = t["symbol"].map(price["avg_close_quoted"])
    t["match"] = t["avg_first"] / t["saved"]
    split = t["match"].map(lambda m: pd.notna(m) and any(
        abs(m * k - 1) <= MAX_DIFF or abs(m / k - 1) <= MAX_DIFF for k in (1.5, 2, 3, 4, 5, 10, 20)))
    t["ok"] = ((t["match"] - 1).abs().le(MAX_DIFF) | split) & t["days_first"].ge(MIN_DAYS) & \
        t["days_later"].ge(MIN_DAYS) & t["zero_later"].le(STALE_SHARE)
    same = t["price_currency"] == t["statement_currency"]
    cross = {k: t["statement_currency"].map(fx[k]) / t["price_currency"].map(fx[k]) for k in fx}
    t["fx_factor"] = np.where(same, 1.0, cross["later"] / cross["first"])
    t["ok"] &= t["fx_factor"].notna()
    t["factor"] = t["avg_later"] / t["avg_first"] * t["fx_factor"]
    info = pd.DataFrame([
        ("June firms in the final sample", len(june)), ("with prices in both windows", int(t["avg_later"].notna().sum())),
        ("first window agrees with the saved average (within 2%)", int((t["match"] - 1).abs().le(MAX_DIFF).sum())),
        ("differs by a later split (cancels out)", int((split & ~(t["match"] - 1).abs().le(MAX_DIFF)).sum())),
        ("used in the check", int(t["ok"].sum())), ("left out", int((~t["ok"]).sum())),
        ("median change of the market value, %", round(100 * (t.loc[t["ok"], "factor"].median() - 1), 2)),
        ("10th percentile of the change, %", round(100 * (t.loc[t["ok"], "factor"].quantile(.1) - 1), 2)),
        ("90th percentile of the change, %", round(100 * (t.loc[t["ok"], "factor"].quantile(.9) - 1), 2))],
        columns=["item", "value"])
    return t[t["ok"]].set_index("symbol")["factor"], info


def rebuild(df, rules, q, min_firms):
    """The final sample of 10.1 and 10.2 on a changed firm table."""
    v = rules["value"]
    cols = {k: [c.strip() for c in str(v[k]).split(",")] for k in ("R3", "R4", "R5", "R6")}
    ok = ~(df[cols["R3"]] == 1).any(axis=1) & (df["balance_sheet_at_end"] == 1) & (df[list(RATIOS)] > 0).any(axis=1)
    ok &= ~(df[cols["R4"]] == 1).any(axis=1) & df[cols["R5"]].notna().all(axis=1) & df[cols["R6"]].notna().all(axis=1)
    ok &= df["iso3"].map(df.loc[ok, "iso3"].value_counts()).ge(min_firms)
    s = df[ok].copy()
    for c in WINSORISED:
        s[c] = clip(s[c], q)
    for r in RATIOS:
        s[r] = clip(s[r].where(s[r] > 0), q)
    return s


def main():
    firm = pd.read_excel(FIRM_XLSX, sheet_name="Firms")
    flags = pd.read_excel(FLAGS_XLSX, sheet_name="Firms")
    s = pd.read_excel(SAMPLE_XLSX, sheet_name="Sample")
    rules = pd.read_excel(RULES_IN, sheet_name="Rules").dropna(subset=["rule_id"]).set_index("rule_id")
    settings = pd.read_excel(RULES_IN, sheet_name="Settings").set_index("setting")["value"]
    q, min_firms = float(settings["winsorise"]), int(rules.loc["R7", "value"])
    rows = []

    # The rebuild must reproduce the final sample before anything is changed
    base = rebuild(firm, rules, q, min_firms)
    assert set(base["symbol"]) == set(s["symbol"]), "rebuild() does not reproduce the final sample"

    # 1. Later price window --------------------------------------------------
    factor, prices = later_window(s, q)
    log("LATER PRICE WINDOW\n" + prices.to_string(index=False))
    f = firm.set_index("symbol").loc[factor.index]
    mcap = f["market_cap"] * factor
    ev = mcap + (f["ev"] - f["market_cap"])
    new = {"ev_sales": ev / f["revenue"].where(f["revenue"] > 0), "ev_ebitda": ev / f["ebitda"].where(f["ebitda"] > 0),
           "pe": mcap / f["net_income"].where(f["net_income"] > 0)}
    for r, (label, sheet) in RATIOS.items():
        d = s[s["symbol"].isin(factor.index)].copy()
        x = d["symbol"].map(new[r])
        d["new"] = x.where(x > 0)
        both = d[d["new"].notna() & d[r].notna()].copy()
        for name, col in (("July-August, same firms", r), ("later price window", "new")):
            b = both.copy()
            b["ln_dv"] = np.log(clip(b[col], q))
            rows += run(name, label, b)
        log(f"{label}: median {both[r].median():.2f} -> {both['new'].median():.2f}, "
            f"correlation of the logs {np.log(both[r]).corr(np.log(both['new'])):.3f}, {len(both):,} firms")

    # 2. Latest balance sheet ------------------------------------------------
    need = flags[(flags["pass_R3"] == 1) & (flags["pass_R0"] == 0)]["symbol"]
    yahoo = pd.read_excel(SHARES_XLSX, sheet_name="Firms").set_index("symbol")["yahoo_shares"]
    new_firm, found = firm.set_index("symbol").copy(), []
    for x in need:
        path = f"{RAW_DIR}/balance/{x.replace('/', '_')}.json"
        row = {"symbol": x, "country": new_firm.loc[x, "country"], "weight_pct": new_firm.loc[x, "weight_pct"]}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                sheets = json.load(fh)["quarterly_balance"]
            end = pd.Timestamp(new_firm.loc[x, "end_date"])
            dates = [k for k, v in sheets.items() if 0 <= (end - pd.Timestamp(k)).days <= MAX_AGE_DAYS
                     and pd.notna(pick(v, ASSETS)) and pd.notna(pick(v, SHARES))]
            if dates:
                k = max(dates)
                v, sh = sheets[k], pick(sheets[k], SHARES)
                row.update({"balance_date": k, "age_days": (end - pd.Timestamp(k)).days, "shares": sh,
                            "share_ratio": sh / yahoo.get(x, np.nan)})
                row["used"] = bool(pd.isna(row["share_ratio"]) or abs(row["share_ratio"] - 1) <= MAX_SHARE_DIFF)
                if row["used"]:
                    z = new_firm.loc[x]
                    assets, fx = pick(v, ASSETS), z["fx_financials_per_usd"] if "fx_financials_per_usd" in z else z["fx_statement_per_usd"]
                    debt, cash = np.nan_to_num(pick(v, DEBT)), np.nan_to_num(pick(v, CASH))
                    if z["price_currency"] == z["statement_currency"]:
                        to = 1.0
                    else:
                        to = z["fx_financials_per_usd"] / z["fx_price_per_usd"] if pd.notna(z.get("fx_price_per_usd")) else np.nan
                    mc = z["avg_price"] * sh * to
                    e = mc + debt - cash
                    new_firm.loc[x, ["balance_sheet_at_end", "market_cap", "ev", "total_assets", "size", "leverage", "roa"]] = [
                        1, mc, e, assets, np.log(assets / fx) if assets > 0 and fx > 0 else np.nan,
                        debt / assets if assets > 0 else np.nan, z["net_income"] / assets if assets > 0 else np.nan]
                    for r, den in (("ev_sales", "revenue"), ("ev_ebitda", "ebitda"), ("pe", "net_income")):
                        num = mc if r == "pe" else e
                        new_firm.loc[x, r] = num / z[den] if pd.notna(z[den]) and z[den] > 0 else np.nan
        found.append(row)
    found = pd.DataFrame(found)
    wide = rebuild(new_firm.reset_index(), rules, q, min_firms)
    added = set(wide["symbol"]) - set(s["symbol"])
    found["in_new_sample"] = found["symbol"].isin(added)
    log(f"\nLATEST BALANCE SHEET\nnon-financial firms without one at the end: {len(found):,}; with one up to six months "
        f"older: {found['balance_date'].notna().sum():,}; share count usable: {int(found['used'].eq(True).sum()):,}")
    log(f"final sample {len(s):,} -> {len(wide):,} firms, {s['iso3'].nunique()} -> {wide['iso3'].nunique()} countries, "
        f"index weight {s['weight_pct'].sum():.1f}% -> {wide['weight_pct'].sum():.1f}%")
    by = found[found["in_new_sample"]].groupby("country").agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"),
                                                              median_age_days=("age_days", "median"))
    log(by.sort_values("firms", ascending=False).head(10).round(2).to_string())
    n_country = pd.DataFrame({"final sample": s["iso3"].value_counts(), "latest balance sheet": wide["iso3"].value_counts()}).fillna(0)
    log(n_country[(n_country.iloc[:, 1] - n_country.iloc[:, 0]) > 0].astype(int).sort_values("latest balance sheet", ascending=False).head(12).to_string())
    for r, (label, sheet) in RATIOS.items():
        d = wide[wide[r].notna()].copy()
        d["ln_dv"] = np.log(d[r])
        rows += run("latest balance sheet", label, d)
        rows += run("latest balance sheet, without India", label, d[d["iso3"] != "IND"], only=("H1", "H2a"))

    # What India's return does to the country variables of M2 and M3 (all of them, not only the tested one)
    story = []
    for r, (label, sheet) in RATIOS.items():
        for name, d in (("final sample", s[s[r].notna()].assign(ln_dv=lambda x: x[f"ln_{r}"])),
                        ("later price window", s[s["symbol"].isin(factor.index)].assign(
                            new=lambda x: x["symbol"].map(new[r])).query("new > 0").assign(ln_dv=lambda x: np.log(clip(x["new"], q)))),
                        ("latest balance sheet", wide[wide[r].notna()].assign(ln_dv=lambda x: np.log(x[r])))):
            for model, rhs in (("M2", f"{FIRM} + corruption_avg5 + growth_avg5 + inflation_avg5"),
                                ("M2 with income instead of corruption", f"{FIRM} + ln_gdppc_avg5 + growth_avg5 + inflation_avg5"),
                                ("M3", f"{FIRM} + {MACRO}")):
                y, X = dmatrices("ln_dv ~ " + rhs + "".join(f" + {t}" for t in TIMING if d[t].nunique() > 1), d, return_type="dataframe")
                codes = pd.factorize(d.loc[y.index, CLUSTER])[0]
                res = smf.ols("ln_dv ~ " + rhs + "".join(f" + {t}" for t in TIMING if d[t].nunique() > 1), d.loc[y.index]).fit(
                    cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
                raw.append(f"{'=' * 78}\nCHECK {name}, country variables | {label} | {model}\n{'=' * 78}\n{res.summary()}\n")
                for v in ("corruption_avg5", "ln_gdppc_avg5", "growth_avg5", "inflation_avg5"):
                    if v in res.params:
                        story.append({"sample": name, "dv": label, "model": model, "variable": v, "coef": res.params[v],
                                      "se": res.bse[v], "p": res.pvalues[v], "p_wcb": wild_cluster_p(y, X, codes, v),
                                      "adj_r2": res.rsquared_adj, "sd": d.loc[y.index, v].std(), "n": int(res.nobs), "clusters": int(codes.max() + 1)})
    story = pd.DataFrame(story)
    log("\nCOUNTRY VARIABLES OF M2 AND M3")
    log(story.round(3).to_string(index=False))
    for name, d in (("final sample", s), ("latest balance sheet", wide)):
        c = d.groupby("iso3")[["corruption_avg5", "ln_gdppc_avg5", "disclosure_last"]].first()
        log(f"{name}: across {len(c)} countries corruption vs income {c.corr().iloc[0, 1]:.3f}, vs disclosure {c.corr().iloc[0, 2]:.3f}")

    # 3. September dispersion --------------------------------------------------
    o = pd.read_csv(SEPT_CSV, low_memory=False).drop_duplicates("resolved_symbol").set_index("resolved_symbol")
    s["sept_n"], s["sept_disp"] = s["symbol"].map(o["analyst_following"]), s["symbol"].map(o["forecast_dispersion"])
    s["sept_ln"] = np.log(0.01 + s["sept_disp"]).where(s["sept_n"] >= 2)
    both = s[["ln_dispersion", "sept_ln"]].dropna()
    disp = pd.DataFrame([("firms with both snapshots", len(both)), ("firms with the October snapshot", int(s["ln_dispersion"].notna().sum())),
                         ("correlation of the logs", round(both.corr().iloc[0, 1], 3)),
                         ("rank correlation", round(both.corr("spearman").iloc[0, 1], 3))], columns=["item", "value"])
    log("\nDISPERSION, 22-23 SEPTEMBER AND 26 OCTOBER 2026\n" + disp.to_string(index=False))
    for r, (label, sheet) in RATIOS.items():
        d = s[s[r].notna() & s["sept_ln"].notna()].copy()
        d["ln_dv"] = d[f"ln_{r}"]
        d["ln_dispersion"], d["ln_analysts"] = d["sept_ln"], np.log(d["sept_n"])
        rows += run("September dispersion", label, d, only=("H2b",))

    out = pd.DataFrame(rows)
    log("\nRESULTS")
    log(out[["check", "hypothesis", "dv", "coef", "se", "p", "p_wcb", "ci_low", "ci_high", "n", "clusters"]]
        .round(3).to_string(index=False))
    with pd.ExcelWriter(OUT_XLSX) as xl:
        out.round(5).to_excel(xl, sheet_name="01_results", index=False)
        prices.to_excel(xl, sheet_name="02_prices", index=False)
        found.to_excel(xl, sheet_name="03_balance", index=False)
        disp.to_excel(xl, sheet_name="04_dispersion", index=False)
        story.round(5).to_excel(xl, sheet_name="05_country_variables", index=False)
    with open(OUT_RAW, "w", encoding="utf-8") as fh:
        fh.write("\n".join(raw))
    log(f"\nWrote: {OUT_XLSX}; {OUT_RAW}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
