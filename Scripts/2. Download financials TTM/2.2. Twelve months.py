"""
================================================================================
STEP 2.2: TWELVE MONTHS
================================================================================

Gives every firm one twelve-month income statement for the study window, July
2025 to June 2026, or as close to it as the firm's reporting allows, and marks
firms that have none.

Yahoo gives each firm one twelve-month figure: its latest (2.1, trailing
income). Where it ends depends on two things:
  - the firm's quarter ends: normal (Mar, Jun, Sep, Dec), or shifted by one
    month (Jan, Apr, Jul, Oct) or by two (Feb, May, Aug, Nov); there is no
    other pattern;
  - how far its reporting had got by the download: some firms had already
    reported the quarter to September 2026, half-yearly reporters were still at
    March 2026.

What each case gets is set in the Input table, by the month in which Yahoo's
twelve months end: used as given, rebuilt from four quarters, or not used.
The table also puts each firm in one of five groups; the groups and their
counts are in Docs/Pipeline overview.md.

Rebuilding. A firm that has already reported its September 2026 quarter shows
twelve months October 2025 - September 2026. The quarterly statement usually
holds five quarters, so July 2025 - June 2026 is the sum of the four quarters
ending September 2025, December 2025, March 2026 and June 2026. The four
quarters must have revenue and lie within MAX_SPAN_DAYS of each other (no
quarter missing in between); if not, the firm is not used. Each item is the
sum of its four quarterly values, and is left empty if any quarter lacks it.
Exceptions: the average share counts are averaged, not summed; the tax rate and
the tax effect of unusual items are not rebuilt (they do not add up). This is
how Yahoo builds its own twelve-month figures: in a test on about 900 firms, the
four latest quarters added up to Yahoo's twelve months within 1% for about 90%
of firms (revenue, net income).

Check. For every rebuilt firm the same sum is made for the four latest quarters
and compared with Yahoo's own twelve months (revenue, net income). A ratio far
from 1 means the firm's quarterly data are not consistent; it is flagged, not
dropped.

The end month is labelled for the analysis: the column end_month, a dummy for
each end month other than June 2026 (end_2026_07 and so on), and a dummy for
rebuilt figures.

Only the income statement is handled here; the balance sheet is chosen in a
later step.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx                   (sheet Firms)
          Output/2. Download financials TTM/2.1. Financials/<symbol>.json  (raw replies)
          Input/2. Download financials TTM/Twelve-month rules.xlsx         (sheets Rules, Not used)
Produces: Output/2. Download financials TTM/2.2. Twelve months.xlsx
          (sheets: Firms - one row per firm: group, whether used, end month,
           dummies, main items, check; Income - every income item, one row per
           used firm; Summary)
================================================================================
"""

import json
import os
import pandas as pd

# ============================== CONFIGURATION ==============================

TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
REPLIES_DIR = r"Output/2. Download financials TTM/2.1. Financials"
RULES_PATH = r"Input/2. Download financials TTM/Twelve-month rules.xlsx"
OUTPUT_PATH = r"Output/2. Download financials TTM/2.2. Twelve months.xlsx"

WINDOW_END_MONTH = "2026-06"   # end of the study window; every other end month gets a dummy
MAX_SPAN_DAYS = 300            # first to last of four quarters is about 273 days; more = a quarter missing
CHECK_TOLERANCE = 0.02         # rebuilt firm flagged if its four latest quarters differ from Yahoo's by more

# Items (yfinance names, spaces removed)
AVERAGED_ITEMS = ["BasicAverageShares", "DilutedAverageShares"]     # averaged over the four quarters
NOT_REBUILT = ["TaxRateForCalcs", "TaxEffectOfUnusualItems"]       # ratios, do not add up
REVENUE = ["TotalRevenue", "OperatingRevenue"]
NET_INCOME = ["NetIncomeCommonStockholders", "NetIncome"]
EPS = ["DilutedEPS", "BasicEPS"]
AVERAGE_SHARES = ["DilutedAverageShares", "BasicAverageShares"]

FIRM_COLUMNS = ["symbol", "yahoo_name", "country", "exchange_name", "financials_currency",
                "price_currency", "weight_pct", "market_value_usd"]     # carried over from 1.6

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


CYCLES = {0: "Mar Jun Sep Dec", 1: "Jan Apr Jul Oct", 2: "Feb May Aug Nov"}    # month number mod 3

rules = pd.read_excel(RULES_PATH, sheet_name="Rules", dtype={"yahoo_end_month": str, "end_month_used": str})
not_used = pd.read_excel(RULES_PATH, sheet_name="Not used")
print(f"Rules: {len(rules)} ({RULES_PATH})")
print(rules[["yahoo_end_month", "group", "use", "end_month_used"]].to_string(index=False))
RULE = {r.yahoo_end_month: r for r in rules.itertuples()}
NOT_USED_GROUP = dict(zip(not_used.quarter_ends, not_used.group))
for r in rules.itertuples():
    if r.use not in ("as given", "rebuild"):
        raise ValueError(f"Rule {r.yahoo_end_month}: use must be 'as given' or 'rebuild', not '{r.use}'")
    if CYCLES[int(r.yahoo_end_month[5:7]) % 3] != r.quarter_ends:
        raise ValueError(f"Rule {r.yahoo_end_month}: quarter_ends should be {CYCLES[int(r.yahoo_end_month[5:7]) % 3]}")
missing = (set(CYCLES.values()) | {"unknown"}) - set(NOT_USED_GROUP)
if missing:
    raise ValueError(f"Sheet 'Not used' has no group for: {missing}")

firms = pd.read_excel(TICKERS_PATH, sheet_name="Firms")[FIRM_COLUMNS]
print(f"\nFirms: {len(firms):,} ({TICKERS_PATH})")


def clean(statement):
    """{period end: {item: value}} with spaces removed from item names (the quarterly names have them)."""
    return {e: {k.replace(" ", ""): v for k, v in vals.items()} for e, vals in statement.items()}


def pick(values, names):
    for n in names:
        if values.get(n) is not None:
            return values[n]
    return None


def four_quarters(qi, end_month):
    """Period ends of the four quarters with revenue ending in end_month, or None if not available."""
    ends = sorted(e for e, v in qi.items() if pick(v, REVENUE) is not None)
    last = [e for e in ends if e[:7] == end_month]
    if not last:
        return None
    four = [e for e in ends if e <= last[-1]][-4:]
    if len(four) < 4 or (pd.Timestamp(four[-1]) - pd.Timestamp(four[0])).days > MAX_SPAN_DAYS:
        return None
    return four


def add_up(quarters):
    """Twelve months from four quarterly statements ({item: value} each)."""
    out = {}
    for k in dict.fromkeys(k for q in quarters for k in q):
        vals = [q.get(k) for q in quarters]
        if k in NOT_REBUILT or any(v is None for v in vals):
            continue
        out[k] = sum(vals) / 4 if k in AVERAGED_ITEMS else sum(vals)
    return out


rows, income = [], []
for s in firms.symbol:
    with open(os.path.join(REPLIES_DIR, file_name(s) + ".json"), encoding="utf-8") as fh:
        d = json.load(fh)
    tr, qi = clean(d["trailing_income"]), clean(d["quarterly_income"])
    tr_ends = sorted(e for e, v in tr.items() if pick(v, REVENUE) is not None)
    q_ends = sorted(e for e, v in qi.items() if pick(v, REVENUE) is not None)
    yahoo_end = tr_ends[-1] if tr_ends else None
    month = yahoo_end or (q_ends[-1] if q_ends else None)
    row = {"symbol": s, "quarter_ends": CYCLES[int(month[5:7]) % 3] if month else "unknown",
           "yahoo_end": yahoo_end}
    rule = RULE.get(yahoo_end[:7]) if yahoo_end else None
    values = None
    if rule is None:
        how = (f"not used: twelve months end {yahoo_end[:7]}" if yahoo_end
               else "not used: no twelve-month figure with revenue")
    elif rule.use == "as given":
        values, end, how = tr[yahoo_end], yahoo_end, "Yahoo twelve months, as given"
    else:
        four = four_quarters(qi, rule.end_month_used)
        if four is None:
            how = f"not used: four quarters to {rule.end_month_used} not available"
        else:
            values, end, how = add_up([qi[e] for e in four]), four[-1], "rebuilt from four quarters"
            row["quarters_added"] = ", ".join(four)
            # check: the four latest quarters, added the same way, against Yahoo's own twelve months
            latest = four_quarters(qi, yahoo_end[:7])
            latest_sum = add_up([qi[e] for e in latest]) if latest else {}
            ratios = []
            for name, names in [("revenue", REVENUE), ("net_income", NET_INCOME)]:
                a, b = pick(latest_sum, names), pick(tr[yahoo_end], names)
                row[f"check_{name}_ratio"] = round(a / b, 4) if a is not None and b else None
                ratios.append(row[f"check_{name}_ratio"])
            row["check"] = ("not possible" if ratios[0] is None
                            else "off" if any(r is not None and abs(r - 1) > CHECK_TOLERANCE for r in ratios)
                            else "ok")
    row["group"] = rule.group if rule is not None else NOT_USED_GROUP[row["quarter_ends"]]
    row["used"] = values is not None
    row["how"] = how
    if values is not None:
        row.update({"end_date": end, "end_month": end[:7], "rebuilt": int(how.startswith("rebuilt")),
                    "revenue": pick(values, REVENUE), "net_income": pick(values, NET_INCOME),
                    "eps": pick(values, EPS), "average_shares": pick(values, AVERAGE_SHARES)})
        income.append({"symbol": s, "end_date": end, "how": how, **values})
    rows.append(row)

out = firms.merge(pd.DataFrame(rows), on="symbol")
dummies = []
for m in sorted(set(rules.end_month_used) - {WINDOW_END_MONTH}):
    col = f"end_{m.replace('-', '_')}"
    out[col] = (out.end_month == m).astype(int).where(out.used)     # empty for firms not used
    dummies.append(col)
out = out[["symbol", "yahoo_name", "group", "used", "how", "quarter_ends", "yahoo_end", "end_date", "end_month",
           "rebuilt"] + dummies +
          ["revenue", "net_income", "eps", "average_shares", "financials_currency", "price_currency",
           "quarters_added", "check", "check_revenue_ratio", "check_net_income_ratio",
           "country", "exchange_name", "weight_pct", "market_value_usd"]]
inc = pd.DataFrame(income)

# ---- summary ----
by_group = pd.DataFrame([{"group": g, "firms": len(x), "weight_pct": x.weight_pct.sum(),
                          "firms_used": int(x.used.sum()), "weight_used": x.weight_pct[x.used].sum(),
                          "firms_dropped": int((~x.used).sum()), "weight_dropped": x.weight_pct[~x.used].sum()}
                         for g, x in list(out.groupby("group")) + [("total", out)]]).round(2)
by_end = (out[out.used].groupby(["end_month", "how"])
          .agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum")).round(2).reset_index())
by_how = out.how.value_counts().rename_axis("how").reset_index(name="firms")
checks = out.check.value_counts().rename_axis("check of rebuilt firms").reset_index(name="firms")
print("\nBy group:\n" + by_group.to_string(index=False))
print("\nUsed, by end month:\n" + by_end.to_string(index=False))
print("\nBy outcome:\n" + by_how.to_string(index=False))
print("\nCheck of rebuilt firms:\n" + checks.to_string(index=False))
print(f"\nUsed firms with net income: {out[out.used].net_income.notna().sum():,} of {int(out.used.sum()):,}")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    inc.to_excel(xl, sheet_name="Income", index=False)
    row0 = 0
    for t in [by_group, by_end, by_how, checks]:
        t.to_excel(xl, sheet_name="Summary", index=False, startrow=row0)
        row0 += len(t) + 2
print("\nWrote:", OUTPUT_PATH)
