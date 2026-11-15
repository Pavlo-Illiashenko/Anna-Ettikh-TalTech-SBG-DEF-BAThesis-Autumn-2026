"""Step 15 - FY2025 annual financials priced at the Q1 2026 average: the design
as originally specified.

Why this exists. `.info` (step 4) returns trailing-twelve-month financials and a
price as of the moment of the call - a September 2026 enterprise value over
revenue to June 2026. The design fixed in the 16 June email is 2025 annual
financials priced with an average daily price over Q1 2026, to avoid look-ahead.
This step builds that cross-section next to the TTM one, so either can be used
by switching `config.BASIS`; nothing from step 4 is overwritten.

What is pulled, per resolved firm (no re-resolution - the symbols, country key
and every repair come from `countrykey.repaired()`):
  statements  annual income statement + balance sheet  -> cache_annual/<sym>.json
  prices      daily Close, 2026-01-01 .. 2026-09-30     -> cache_prices/<sym>.json
  fx          daily rates for every currency pair used  -> cache_prices/FX_<pair>.json

FISCAL YEAR RULE. "FY2025" = the latest annual period whose end date falls in
calendar 2025 (config.FY_WINDOW). Apple's FY2025 ends September 2025, Toyota's
March 2025, most firms' December 2025. A firm with no period ending in 2025 has
no FY2025 and drops out of the annual DVs, reported as such.

MARKET CAP AT THE Q1 2026 AVERAGE. Computed as Yahoo's own marketCap (step 4,
observed on the pull date) scaled by the ratio of the Q1 2026 average Close to
the Close on the pull date, both from the same split-adjusted series:

    mcap_q1 = marketCap_pull * mean(Close, Q1 2026) / Close(pull date) * fx_q1

Rescaling Yahoo's figure, rather than multiplying price by a share count,
inherits two things Yahoo already gets right: multi-class share structures and
quote sub-units (GBp, ZAc, ILA are pence/cents, KWF is fils; marketCap is in the
major unit). Splits between Q1 and the pull date cancel because
both prices come from one split-adjusted series. What it assumes is that the
share count did not change between Q1 and September 2026; buybacks and
issuance over six months are small for almost every firm, and stated as a
limitation.

CURRENCY. 1,168 firms (12%) quote in one currency and report in another - Hong
Kong-listed Chinese firms quote in HKD and report in CNY. **marketCap_pull is in
the QUOTE currency**, so it is converted in full at the Q1 2026 average rate:
fx_q1 = mean(rate, Q1 2026), report units per quote unit. Same-currency firms, and
sub-unit pairs such as GBp/GBP, have fx_q1 = 1 exactly.

An earlier version assumed marketCap_pull was already in the reporting currency,
"verified" because EV/revenue matched Yahoo's own enterpriseToRevenue. That check
was circular: Yahoo builds enterpriseToRevenue from the same mixed-currency
marketCap. Infosys on NSE shows enterpriseToRevenue 211 (INR market cap over USD
revenue). Measured 2026-10-21 against price x sharesOutstanding in the step-4
cache, 191 cross-currency firms carry marketCap unambiguously in the quote
currency and none clearly in the reporting currency. Against Yahoo's per-share
trailingPE, which is currency-consistent and so not circular, the out-of-band
cross-currency P/Es fall from 207 to 52 of 645 after full conversion. `report()`
prints that check on every build. Yahoo's step-4 `enterpriseValue` carries the
same defect, so the TTM basis is wrong for these firms too, and is not fixed here.

    EV        = mcap_q1 + Total Debt - Cash (FY2025 balance sheet)
    EV/Sales  = EV / Total Revenue             (FY2025)
    EV/EBITDA = EV / EBITDA                    (FY2025)
    P/E       = mcap_q1 / Net Income Common Stockholders (FY2025)

CONSISTENCY CHECKS (config.REVENUE_CHECK, config.MAX_DAILY_JUMP) drop a firm's
annual DVs when FY2025 revenue is more than 3x away from TTM revenue - Yahoo's
statements endpoint sometimes reports in a different currency from its own label -
or when the price series has a one-day move above 3x (an unadjusted bonus issue or
a pence/pound switch). 96 firms on the full run.

The EV formula is the one Yahoo uses for `.info` enterpriseValue, so the two
bases differ in period, not in definition. Cash is cash plus short-term
investments where reported, falling back to cash and equivalents.

Usage: 15_pull_annual.py [--prices] [--statements] [--build] [--offline]
                         [--retry-errors] [--limit N] [--reverse]
With no phase flag, runs all three. Every response is cached, so an interrupted
run resumes where it stopped. `--offline` refuses any network call.
"""
import json
import sys
import time
import numpy as np
import pandas as pd
import yfinance as yf
import config
import countrykey

try:
    from yfinance.exceptions import YFRateLimitError
except Exception:          # older yfinance
    YFRateLimitError = ()

PRICE_START, PRICE_END = "2026-01-01", "2026-10-01"   # Q1 window + pull date
SUBUNIT = {"GBp": "GBP", "GBX": "GBP", "ZAc": "ZAR", "ILA": "ILS", "KWF": "KWD"}

INCOME = {"revenue": ["Total Revenue", "Operating Revenue"],
          "ebitda": ["EBITDA", "Normalized EBITDA"],
          "net_income": ["Net Income Common Stockholders", "Net Income"]}
BALANCE = {"total_debt": ["Total Debt"],
           "cash": ["Cash Cash Equivalents And Short Term Investments",
                    "Cash And Cash Equivalents"],
           "total_assets": ["Total Assets"],
           "equity": ["Common Stock Equity", "Stockholders Equity"]}


class CacheMiss(RuntimeError):
    pass


def _path(d, sym):
    return d / f"{str(sym).replace('/', '_')}.json"


def _frame_to_dict(f):
    """Statement DataFrame (rows = items, cols = period ends) -> JSON-safe dict."""
    if f is None or f.empty:
        return {}
    f = f.astype(float).replace([np.inf, -np.inf], np.nan)
    return {str(pd.Timestamp(c).date()): {k: (None if pd.isna(v) else float(v))
                                          for k, v in f[c].items()}
            for c in f.columns}


# --------------------------------------------------------------------------
# statements
# --------------------------------------------------------------------------
def fetch_statements(sym, offline=False, retry_errors=False):
    p = _path(config.ANNUAL_CACHE_DIR, sym)
    if p.exists():
        d = json.loads(p.read_text())
        if not (retry_errors and "_error" in d):
            return d, True
    if offline:
        raise CacheMiss(f"{sym}: statements not cached and --offline is set")
    for attempt in range(6):
        try:
            t = yf.Ticker(sym)
            d = {"income": _frame_to_dict(t.income_stmt),
                 "balance": _frame_to_dict(t.balance_sheet),
                 "fetched_utc": pd.Timestamp.utcnow().isoformat()}
            break
        except YFRateLimitError:
            wait = 60 * (attempt + 1)
            print(f"  rate-limited on {sym}; sleeping {wait}s", flush=True)
            time.sleep(wait)
        except Exception as e:
            d = {"_error": f"{type(e).__name__}: {e}"}
            break
    else:
        d = {"_error": "rate-limited 6 times"}
    p.write_text(json.dumps(d))
    time.sleep(config.REQUEST_PAUSE)
    return d, False


# --------------------------------------------------------------------------
# prices and FX
# --------------------------------------------------------------------------
def _store_series(sym, s):
    s = s.dropna()
    _path(config.PRICE_CACHE_DIR, sym).write_text(json.dumps(
        {"dates": [str(i.date()) for i in s.index], "close": [float(v) for v in s]}))


def _empty_series(sym):
    p = _path(config.PRICE_CACHE_DIR, sym)
    return p.exists() and not json.loads(p.read_text())["close"]


def fetch_prices(symbols, offline=False, chunk=100, retry_errors=False):
    """Batched daily Close. Split-adjusted, NOT dividend-adjusted (auto_adjust=False).

    A symbol the batch fails on is cached as an empty series, so the run never
    stalls on it; --retry-errors refetches those, since a batch failure is often
    transient rather than a real absence of prices."""
    todo = [s for s in symbols if not _path(config.PRICE_CACHE_DIR, s).exists()
            or (retry_errors and _empty_series(s))]
    print(f"prices: {len(symbols) - len(todo)} cached, {len(todo)} to fetch")
    if todo and offline:
        raise CacheMiss(f"{len(todo)} price series not cached and --offline is set")
    for i in range(0, len(todo), chunk):
        part = todo[i:i + chunk]
        for attempt in range(6):
            try:
                h = yf.download(part, start=PRICE_START, end=PRICE_END,
                                auto_adjust=False, actions=False, group_by="ticker",
                                threads=True, progress=False)
                break
            except YFRateLimitError:
                time.sleep(60 * (attempt + 1))
        else:
            raise RuntimeError("price download rate-limited 6 times")
        for s in part:
            try:
                col = h[s]["Close"] if isinstance(h.columns, pd.MultiIndex) else h["Close"]
            except KeyError:
                col = pd.Series(dtype=float)
            _store_series(s, col)
        print(f"  prices {min(i + chunk, len(todo))}/{len(todo)}", flush=True)
        time.sleep(config.REQUEST_PAUSE)


def load_series(sym):
    p = _path(config.PRICE_CACHE_DIR, sym)
    if not p.exists():
        return pd.Series(dtype=float)
    d = json.loads(p.read_text())
    return pd.Series(d["close"], index=pd.to_datetime(d["dates"]), dtype=float)


def fetch_fx(pairs, offline=False):
    """pairs: {(quote_ccy, report_ccy)}. Stores rate = report units per quote unit."""
    for a, b in sorted(pairs):
        key = f"FX_{a}{b}"
        if _path(config.PRICE_CACHE_DIR, key).exists():
            continue
        if offline:
            raise CacheMiss(f"{key} not cached and --offline is set")
        s = pd.Series(dtype=float)
        for tick, invert in ((f"{a}{b}=X", False), (f"{b}{a}=X", True)):
            h = yf.download(tick, start=PRICE_START, end=PRICE_END,
                            auto_adjust=False, actions=False, progress=False)
            if len(h):
                c = h["Close"]
                c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
                s = (1 / c) if invert else c
                break
        _store_series(key, s)
        print(f"  fx {a}->{b}: {len(s)} days", flush=True)
        time.sleep(config.REQUEST_PAUSE)


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------
def _pick(stmt, names):
    for n in names:
        v = stmt.get(n)
        if v is not None:
            return v, n
    return None, None


def _fy(statement, lo, hi):
    """Latest period ending inside [lo, hi], and the period before it."""
    ends = sorted((pd.Timestamp(k) for k in statement), reverse=True)
    inside = [e for e in ends if pd.Timestamp(lo) <= e <= pd.Timestamp(hi)]
    if not inside:
        return None, None
    fy = inside[0]
    prior = [e for e in ends if 300 <= (fy - e).days <= 430]
    return fy, (prior[0] if prior else None)


def _window_mean(s, lo, hi):
    w = s[(s.index >= lo) & (s.index <= hi)]
    return (w.mean() if len(w) else np.nan), len(w)


def _on_or_before(s, day):
    w = s[s.index <= day]
    return w.iloc[-1] if len(w) else np.nan


def build(base, info_extra):
    lo, hi = config.FY_WINDOW
    q_lo, q_hi = config.PRICE_WINDOW
    rows = []
    for r in base.itertuples():
        sym = r.resolved_symbol
        rec = {"isin": r.isin, "resolved_symbol": sym}
        st = json.loads(_path(config.ANNUAL_CACHE_DIR, sym).read_text()) \
            if _path(config.ANNUAL_CACHE_DIR, sym).exists() else {"_error": "not fetched"}
        rec["stmt_error"] = st.get("_error")
        inc, bal = st.get("income", {}), st.get("balance", {})

        fy, prior = _fy(inc, lo, hi)
        rec["fy_end"] = fy
        if fy is not None:
            i_fy = inc[str(fy.date())]
            for k, names in INCOME.items():
                rec[k], rec[f"{k}_item"] = _pick(i_fy, names)
            if prior is not None:
                rec["revenue_prior"], _ = _pick(inc[str(prior.date())], INCOME["revenue"])
            # Balance sheet at the same period end; Yahoo keys both by period end.
            b_fy = bal.get(str(fy.date()), {})
            for k, names in BALANCE.items():
                rec[k], rec[f"{k}_item"] = _pick(b_fy, names)

        # Price: Q1 average and pull-date close from one split-adjusted series.
        s = load_series(sym)
        rec["price_q1_mean"], rec["price_q1_days"] = _window_mean(s, q_lo, q_hi)
        pull_day = r.price_time.normalize() if pd.notna(r.price_time) else pd.NaT
        rec["price_pull"] = _on_or_before(s, pull_day) if pd.notna(pull_day) else np.nan
        # Largest one-day move between the start of Q1 and the pull date. The
        # rescaling assumes one consistent series; a factor-3 jump in a day is
        # almost always a broken one - an unadjusted bonus issue (common in
        # Turkey) or a pence/pound switch on London lines (BCG.L: 190 -> 2.27).
        w = s[(s.index >= q_lo) & (s.index <= pull_day)] if pd.notna(pull_day) else s.iloc[:0]
        w = w[w > 0]
        rec["max_daily_jump"] = (float(np.exp(np.abs(np.log(w).diff()).max()))
                                 if len(w) > 1 else np.nan)

        ex = info_extra.get(sym, {})
        qc = SUBUNIT.get(ex.get("currency"), ex.get("currency"))
        rc = ex.get("financialCurrency") or qc
        rec["quote_ccy"], rec["report_ccy"] = ex.get("currency"), rc
        if qc == rc or qc is None:
            rec["fx_q1"] = 1.0
        else:
            fx = load_series(f"FX_{qc}{rc}")
            m, _ = _window_mean(fx, q_lo, q_hi)
            rec["fx_q1"] = m if (m and m > 0) else np.nan

        rec["marketCap_pull"] = r.marketCap
        rows.append(rec)

    a = pd.DataFrame(rows)
    num = ["revenue", "ebitda", "net_income", "revenue_prior", "total_debt", "cash",
           "total_assets", "equity", "price_q1_mean", "price_pull", "fx_q1",
           "marketCap_pull"]
    for c in num:
        a[c] = pd.to_numeric(a.get(c), errors="coerce")
    a["mcap_q1"] = a.marketCap_pull * a.price_q1_mean / a.price_pull * a.fx_q1
    # Missing debt/cash count as zero only when the balance sheet exists at all:
    # a firm with no debt line usually has no debt; a firm with no balance sheet
    # has no EV.
    have_bs = a.total_assets.notna()
    a["ev_q1"] = (a.mcap_q1 + a.total_debt.fillna(0).where(have_bs)
                  - a.cash.fillna(0).where(have_bs))
    a["ev_sales"] = a.ev_q1 / a.revenue
    a["ev_ebitda"] = a.ev_q1 / a.ebitda
    a["pe"] = a.mcap_q1 / a.net_income
    # CONSISTENCY CHECK. Yahoo's statements endpoint does not always report in the
    # currency `.info` labels as financialCurrency: HCL Technologies' annual
    # figures arrive in INR against a USD label (x79), Doosan Bobcat's in KRW
    # against USD (x1,388), MODEC's in USD against JPY. Nothing in the payload says
    # so. FY2025 revenue and TTM revenue to June 2026 overlap by at least six
    # months, so they should be of the same order; a ratio outside [1/3, 3] is a
    # unit or currency mismatch far more often than real growth, and the firm's
    # annual DVs are dropped (`consistent` = False) rather than trusted.
    ttm = base.set_index("resolved_symbol")["totalRevenue"]
    a["revenue_ttm"] = pd.to_numeric(a.resolved_symbol.map(ttm), errors="coerce")
    a["revenue_ratio_vs_ttm"] = a.revenue / a.revenue_ttm
    checkable = (a.revenue > 0) & (a.revenue_ttm > 0)
    lo, hi = config.REVENUE_CHECK
    a["revenue_ok"] = ~checkable | a.revenue_ratio_vs_ttm.between(lo, hi)
    a["price_ok"] = ~(pd.to_numeric(a.max_daily_jump, errors="coerce") > config.MAX_DAILY_JUMP)
    a["consistent"] = a.revenue_ok & a.price_ok
    a["revenue_growth"] = a.revenue / a.revenue_prior - 1
    a["leverage"] = a.total_debt / a.total_assets
    a["roa"] = a.net_income / a.total_assets
    a["months_fy_to_q1"] = ((pd.Timestamp(q_lo) + (pd.Timestamp(q_hi) - pd.Timestamp(q_lo)) / 2
                            - pd.to_datetime(a.fy_end)).dt.days / 30.44).round(1)
    a = a.replace([np.inf, -np.inf], np.nan)
    out = config.OUTPUT_DIR / "annual_raw.csv"
    a.to_csv(out, index=False)
    print(f"wrote {out} - {len(a)} firms")
    return a


def report(a, base):
    lo, hi = config.FY_WINDOW
    n = len(a)
    print("\n" + "=" * 70 + "\nANNUAL BASIS - FY2025 financials, Q1 2026 average price\n" + "=" * 70)
    print(f"firms                          {n}")
    print(f"statement fetch errors         {int(a.stmt_error.notna().sum())}")
    print(f"no period ending in {lo[:4]}       {int(a.fy_end.isna().sum())}")
    fy = pd.to_datetime(a.fy_end).dropna()
    print("FY2025 end month (top 5)       "
          + ", ".join(f"{m:%b}: {k}" for m, k in
                      fy.dt.to_period('M').dt.to_timestamp().value_counts().head(5).items()))
    print(f"no Q1 2026 price               {int((a.price_q1_days == 0).sum())}")
    print(f"Q1 trading days, median        {a.price_q1_days.median():.0f}")
    print(f"converted quote -> report ccy  {int((a.fx_q1.sub(1).abs() > 1e-9).sum())} "
          f"(missing rate: {int(a.fx_q1.isna().sum())})")
    print(f"failed revenue check           {int((~a.revenue_ok).sum())} "
          f"(FY2025/TTM revenue outside 1/3..3)")
    print(f"failed price check             {int((~a.price_ok).sum())} "
          f"(a one-day move above x{config.MAX_DAILY_JUMP:g})")
    print(f"-> annual DVs dropped for      {int((~a.consistent).sum())} firms")
    for dv, num, den in (("EV/Sales", "ev_q1", "revenue"), ("EV/EBITDA", "ev_q1", "ebitda"),
                         ("P/E", "mcap_q1", "net_income")):
        ok = (a[num] > 0) & (a[den] > 0) & a.consistent
        print(f"usable {dv:10s}              {int(ok.sum())}")

    # Cross-check against the TTM basis: same firms, different period. A median
    # near 1 with a few-percent spread is expected; a factor of 10 or 100 is a
    # unit error (the sort the GBp/ZAc sub-units would produce). Run on the firms
    # that passed the consistency check, so it tests what the DVs actually use.
    # Same-currency firms only: Yahoo's TTM enterpriseValue leaves cross-currency
    # market caps in the quote currency, so for those firms the TTM side is the
    # one that is wrong (see CURRENCY in the module docstring).
    m = a[a.consistent].merge(base[["resolved_symbol", "enterpriseValue", "totalRevenue",
                                    "sector"]], on="resolved_symbol")
    same = m.quote_ccy.map(lambda c: SUBUNIT.get(c, c)) == m.report_ccy
    ok = ((m.ev_q1 > 0) & (m.revenue > 0) & (m.enterpriseValue > 0)
          & (m.totalRevenue > 0) & same)
    r = (m.ev_q1 / m.revenue) / (m.enterpriseValue / m.totalRevenue)
    r = r[ok]
    print(f"\ncross-check annual EV/Sales / TTM EV/Sales, same-currency firms (n={len(r)}):")
    print(f"  median {r.median():.3f}   IQR {r.quantile(.25):.3f}-{r.quantile(.75):.3f}")
    for k in (2, 3, 10):
        print(f"  off by more than {k:>2}x       {int((np.abs(np.log(r)) > np.log(k)).sum())}")
    bad = m[ok][np.abs(np.log(r)) > np.log(10)]
    if len(bad):
        print("  worst (check these by hand):")
        print(bad.assign(ratio=r[bad.index])[["resolved_symbol", "sector", "quote_ccy",
                                               "report_ccy", "ratio"]]
              .sort_values("ratio").head(15).to_string(index=False))
        fin = bad.sector.astype(str).str.contains("Financial|Real Estate", na=False)
        print(f"  of the >10x cases, financials/real estate (no EV multiple): "
              f"{int(fin.sum())} of {len(bad)}")

    # The non-circular currency check. Yahoo's trailingPE is price / EPS, both per
    # share and in the quote currency, so it does not inherit the marketCap currency
    # problem that enterpriseValue does. Annual P/E against it, split by whether the
    # firm quotes and reports in different currencies: the two out-of-band shares
    # should be similar. A cross-currency share far above the same-currency one
    # means market caps are being left in the wrong currency again.
    m = a[a.consistent].merge(base[["resolved_symbol", "trailingPE"]], on="resolved_symbol")
    tpe = pd.to_numeric(m.trailingPE, errors="coerce")
    ok = (m.pe > 0) & (tpe > 0)
    xccy = (m.quote_ccy.map(lambda c: SUBUNIT.get(c, c)) != m.report_ccy)
    r = m.pe / tpe
    print("\ncross-check annual P/E / Yahoo trailingPE, share outside 1/3..3:")
    for label, sel in (("same currency", ok & ~xccy), ("cross-currency", ok & xccy)):
        out = ((r < 1 / 3) | (r > 3))[sel]
        print(f"  {label:15s} n={int(sel.sum()):5d}  outside {int(out.sum()):4d} "
              f"({out.mean() * 100:.1f}%)  median ratio {r[sel].median():.3f}")


def main():
    offline = "--offline" in sys.argv
    phases = {p for p in ("--prices", "--statements", "--build") if p in sys.argv} or \
        {"--prices", "--statements", "--build"}
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None

    base, _ = countrykey.repaired(basis="ttm")
    if limit:
        base = base.head(limit)
    syms = base.resolved_symbol.tolist()

    # Quote and reporting currency live in the step-4 cache, not in full_raw.csv.
    extra = {}
    for s in syms:
        try:
            d = json.loads((config.CACHE_DIR / f"{s.replace('/', '_')}.json").read_text())
        except Exception:
            d = {}
        extra[s] = {"currency": d.get("currency"),
                    "financialCurrency": d.get("financialCurrency")}

    if "--prices" in phases:
        fetch_prices(syms, offline=offline, retry_errors="--retry-errors" in sys.argv)
        pairs = set()
        for e in extra.values():
            q = SUBUNIT.get(e["currency"], e["currency"])
            rc = e["financialCurrency"] or q
            if q and rc and q != rc:
                pairs.add((q, rc))
        fetch_fx(pairs, offline=offline)

    if "--statements" in phases:
        n_new = 0
        # --reverse lets a second process work from the other end of the list;
        # each skips whatever the other has already cached.
        order = syms[::-1] if "--reverse" in sys.argv else syms
        for i, s in enumerate(order, 1):
            _, cached = fetch_statements(s, offline=offline,
                                         retry_errors="--retry-errors" in sys.argv)
            n_new += not cached
            if i % 100 == 0:
                print(f"  statements {i}/{len(syms)} ({n_new} fetched)", flush=True)
        print(f"statements: {len(syms)} firms, {n_new} fetched this run")

    if "--build" in phases:
        a = build(base, extra)
        report(a, base)


if __name__ == "__main__":
    main()
