"""Step 12 - freeze the cross-section so it can be reproduced and defended.

Why this exists. `.info` returns prices as of the moment it is called, and the
only thing pinning this sample to September 2026 is `cache/`, which is
gitignored. If the cache is lost, re-running the pipeline produces a different
cross-section and every number in the thesis becomes unreproducible. SGB also
requires raw software output as an electronic appendix.

Writes:
  output/MANIFEST.txt                 what this cross-section is, with checksums
  to_upload/Output/cache_<asof>.tar.gz    the raw responses, for OneDrive

Verify a rebuild afterwards with:
  ./.venv/bin/python 04_pull_yahoo.py --all --offline
which refuses to touch the network, so any drift is a hard error.
"""
import hashlib
import subprocess
import sys
import tarfile
import pandas as pd
import config

FILES = ["full_raw.csv", "annual_raw.csv", "usd_rates_q1.csv", "analysis_sample.csv",
         "exclusion_ledger.csv", "holdings_symbols.csv",
         "holdings_clean.csv", "country_vars.csv", "holdings_asof.txt"]
# Every raw-response directory. The archive carries all of them: step 4's `.info`
# pull and step 15's statements/prices are each unrepeatable on their own.
CACHES = [config.CACHE_DIR, config.ANNUAL_CACHE_DIR, config.PRICE_CACHE_DIR]
MAPPING = ["country_key.csv", "symbol_overrides.csv", "symbol_corrections.csv",
           "symbol_exclusions.csv"]


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _asof():
    txt = (config.OUTPUT_DIR / "holdings_asof.txt").read_text()
    for line in txt.splitlines():
        if line.startswith("as_of="):
            return line.split("=", 1)[1].strip().replace("/", "-")
    return "unknown"


def manifest():
    import countrykey
    raw = pd.read_csv(config.OUTPUT_DIR / "full_raw.csv", low_memory=False)
    res, info = countrykey.repaired(df=raw)
    ok = countrykey.usable(res, "EV/Sales")

    try:
        rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=config.REPO,
                             capture_output=True, text=True).stdout.strip() or "n/a"
    except Exception:
        rev = "n/a"

    L = []
    L.append("CROSS-SECTION MANIFEST")
    L.append("=" * 60)
    L.append(f"written                 {pd.Timestamp.utcnow():%Y-%m-%d %H:%M} UTC")
    L.append(f"git revision            {rev}")
    L.append(f"holdings as of          {_asof()}")
    L.append("")
    L.append(f"WHAT THE PERIOD IS - state this in every table title  [BASIS = {info['basis']}]")
    if info["basis"] == "annual":
        e = res[ok]
        fy = e["a_fy_end"]
        L.append(f"  financials basis      FY2025 annual: latest fiscal year ending in "
                 f"{config.FY_WINDOW[0]} .. {config.FY_WINDOW[1]}")
        L.append(f"  fiscal year ends      {fy.min():%Y-%m-%d} .. {fy.max():%Y-%m-%d}, "
                 f"{int((fy.dt.month == 12).sum())} of {int(fy.notna().sum())} in December")
        L.append(f"  price                 mean daily Close, {config.PRICE_WINDOW[0]} .. "
                 f"{config.PRICE_WINDOW[1]} (median {e['a_price_q1_days'].median():.0f} days)")
        L.append(f"  market cap            Yahoo marketCap at {res['price_time'].dt.date.mode()[0]}"
                 f" rescaled to the Q1 mean price and FX (15_pull_annual.py)")
    else:
        L.append(f"  price observed        {res['price_time'].min():%Y-%m-%d}"
                 f" .. {res['price_time'].max():%Y-%m-%d}")
        L.append(f"  price, modal date     {res['price_time'].dt.date.mode()[0]}")
        L.append(f"  financials basis      trailing twelve months, NOT a fiscal year")
        L.append(f"  TTM window ends       median {res['ttm_quarter_end'].median():%Y-%m-%d}"
                 f"  ({int((res['ttm_quarter_end'] >= '2026-04-01').sum())} of "
                 f"{int(res['ttm_quarter_end'].notna().sum())} in 2026Q2 or later)")
    L.append("")
    L.append("COUNTS - on the repaired cross-section (countrykey.repaired)")
    L.append(f"  holdings in scope     {info['rows_in']}")
    L.append(f"  resolved              {info['resolved']} "
             f"({info['resolved']/info['rows_in']:.1%})")
    L.append(f"  inf values coerced    {info['n_inf']}  (trailingPE)")
    L.append(f"  NVDR lines dropped    {info['n_nvdr']}  (Thai /F + -R pairs)")
    L.append(f"  firms in cross-sect.  {info['n_firms']}")
    L.append(f"  EV/Sales usable       {int(ok.sum())}")
    L.append(f"  EV/EBITDA usable      {int(countrykey.usable(res, 'EV/EBITDA').sum())}")
    L.append(f"  P/E usable            {int(countrykey.usable(res, 'P/E').sum())}")
    L.append(f"  countries (Yahoo)     {res['country'].nunique()}")
    L.append("")
    L.append("CHECKSUMS (md5)")
    for f in FILES:
        p = config.OUTPUT_DIR / f
        if p.exists():
            L.append(f"  {f:24s} {_md5(p)}  {p.stat().st_size:>10,} B")
    for f in MAPPING:
        p = config.MAPPING_DIR / f
        if p.exists():
            L.append(f"  mapping/{f:16s} {_md5(p)}  {p.stat().st_size:>10,} B")
    L.append("")
    for d in CACHES:
        n_cache = len(list(d.glob("*.json")))
        L.append(f"{d.name + '/':24s}{n_cache} json responses - THE ONLY COPY")
    L.append("")
    L.append("Rebuild check (must report 0 network calls, identical checksums):")
    L.append("  ./.venv/bin/python 04_pull_yahoo.py --all --offline")
    L.append("  ./.venv/bin/python 15_pull_annual.py --offline")

    out = config.OUTPUT_DIR / "MANIFEST.txt"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nwrote {out}")
    return out


def archive():
    dest = config.REPO / "to_upload" / "Output"
    dest.mkdir(parents=True, exist_ok=True)
    tgz = dest / f"cache_{_asof()}.tar.gz"
    # Refuses to overwrite by default - it may be the only copy. --rebuild-archive
    # replaces it in place (one canonical file); the new archive is a superset.
    if tgz.exists() and "--rebuild-archive" not in sys.argv:
        print(f"{tgz.name} already exists - not overwriting "
              f"(pass --rebuild-archive to add the step-15 caches)")
        return tgz
    n = 0
    tmp = tgz.with_suffix(".tmp")
    with tarfile.open(tmp, "w:gz") as tar:
        for d in CACHES:
            for p in sorted(d.glob("*.json")):
                tar.add(p, arcname=f"{d.name}/{p.name}")
                n += 1
    tmp.replace(tgz)
    print(f"archived {n} responses -> {tgz} "
          f"({tgz.stat().st_size/1e6:.1f} MB)")
    return tgz


if __name__ == "__main__":
    manifest()
    if "--no-archive" not in sys.argv:
        archive()
