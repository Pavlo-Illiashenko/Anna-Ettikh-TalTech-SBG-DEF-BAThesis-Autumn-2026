"""
11.5. Later prices and balance sheets: the extra Yahoo data for the two checks
asked for at the pre-defence (Analysis plan, Deviation 4). Run on 11 December 2026.

What it does
    Prices.  Daily closes from 1 July to 26 October 2026 for the sample firms whose
        twelve months end in June 2026. Both windows (July-August and September-
        October) come from the same download, so a split after the first download
        cancels out in their ratio. Field: Close, adjusted for splits, not for
        dividends, as in step 4.1.
    Balance sheets.  All quarterly balance sheets Yahoo lists for the non-financial
        firms without a balance sheet at the end of their twelve months (rule R0 of
        step 10.1), as in step 2.1.
    Every reply is saved and not requested again on a rerun. Nothing is computed
    here; step 11.6 uses the files. The raw files are licensed data: they stay in
    Output/ and are never published.

Reads:
    Output/10. Estimation sample/10.1. Sample rules.xlsx      (sheet Firms)
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx (sheet Sample)

Produces:
    Output/11. Regressions/11.5. Later prices and balance sheets/prices/batch_*.csv
    Output/11. Regressions/11.5. Later prices and balance sheets/balance/<symbol>.json
    Output/11. Regressions/11.5. Later prices and balance sheets log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.5. Later prices and balance sheets.py"
"""

import json
import os
import time
import warnings

import pandas as pd

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CERTIFICATE_PATH = "Input/0. Certificates/cacert.pem"
RULES_XLSX = "Output/10. Estimation sample/10.1. Sample rules.xlsx"
SAMPLE_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
OUT_DIR = "Output/11. Regressions/11.5. Later prices and balance sheets"
PRICE_DIR, BALANCE_DIR = f"{OUT_DIR}/prices", f"{OUT_DIR}/balance"
OUT_LOG = "Output/11. Regressions/11.5. Later prices and balance sheets log.txt"

START, END = "2026-07-01", "2026-10-27"     # END is exclusive: the last day is 26 October 2026
BATCH = 80
PAUSE_SECONDS = 0.5
RETRIES, RETRY_WAIT_SECONDS = 4, 30

os.environ["CURL_CA_BUNDLE"] = CERTIFICATE_PATH
import yfinance as yf      # noqa: E402  (after the certificate path is set)

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line, flush=True)
    log_lines.append(line)


def attempt(what, fn):
    for k in range(1, RETRIES + 1):
        try:
            return fn()
        except ValueError as e:                       # Yahoo has nothing for these symbols: do not ask again
            log(f"  {what}: {e}")
            return None
        except Exception as e:
            log(f"  {what}: attempt {k} failed ({type(e).__name__}: {str(e)[:100]})")
            time.sleep(RETRY_WAIT_SECONDS * k)
    return None


def closes(symbols):
    d = yf.download(symbols, start=START, end=END, auto_adjust=False, progress=False, threads=True, group_by="column")
    c, v = d["Close"], d["Volume"]
    c = c.stack().rename("close").to_frame().join(v.stack().rename("volume"))
    if c.empty:
        raise ValueError("empty reply")
    c.index.names = ["date", "symbol"]
    return c.reset_index()


def frame(f):
    if f is None or f.empty:
        return {}
    f = f.astype(float)
    return {str(pd.Timestamp(c).date()): {k: (None if pd.isna(v) else float(v)) for k, v in f[c].items()}
            for c in f.columns}


def main():
    os.makedirs(PRICE_DIR, exist_ok=True)
    os.makedirs(BALANCE_DIR, exist_ok=True)
    flags = pd.read_excel(RULES_XLSX, sheet_name="Firms")
    s = pd.read_excel(SAMPLE_XLSX, sheet_name="Sample")
    june = s[(s["end_2026_05"] == 0) & (s["end_2026_07"] == 0) & (s["end_2026_08"] == 0)]["symbol"].tolist()
    log(f"Run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC, yfinance {yf.__version__}")
    log(f"Sample firms with twelve months to June 2026: {len(june):,}")

    done = set()
    files = sorted(f for f in os.listdir(PRICE_DIR) if f.endswith(".csv"))
    for f in files:
        done |= set(pd.read_csv(f"{PRICE_DIR}/{f}", usecols=["symbol"])["symbol"].unique())
    for size in (BATCH, 10):                              # second pass: small batches for what is still missing
        todo = [x for x in june if x not in done]
        log(f"Prices saved: {len(done):,}; to request: {len(todo):,} in batches of {size}")
        for i in range(0, len(todo), size):
            part = todo[i:i + size]
            d = attempt(f"prices {part[0]}...", lambda: closes(part))
            if d is not None:
                files.append(f"batch_{len(files) + 1:03d}.csv")
                d.to_csv(f"{PRICE_DIR}/{files[-1]}", index=False)
                done |= set(d["symbol"].unique())
            time.sleep(PAUSE_SECONDS)
    log(f"Prices for {len(done & set(june)):,} of {len(june):,} firms")

    need = flags[(flags["pass_R3"] == 1) & (flags["pass_R0"] == 0)]["symbol"].tolist()
    path = {x: f"{BALANCE_DIR}/{x.replace('/', '_')}.json" for x in need}
    todo = [x for x in need if not os.path.exists(path[x])]
    log(f"Balance sheets: {len(need):,} firms; to request: {len(todo):,}")
    for k, x in enumerate(todo, 1):
        d = attempt(x, lambda: {"symbol": x, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                                "quarterly_balance": frame(yf.Ticker(x).quarterly_balance_sheet)})
        if d is not None:
            with open(path[x], "w", encoding="utf-8") as fh:
                json.dump(d, fh)
        time.sleep(PAUSE_SECONDS)
        if k % 100 == 0:
            log(f"  {k:,}/{len(todo):,}")
    log(f"Balance sheet replies saved: {sum(os.path.exists(p) for p in path.values()):,} of {len(need):,}")
    with open(OUT_LOG, "a", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
