"""Step 6 - stamp provenance and publish results to the shared OneDrive folder.

Writes output/README.txt recording the commit that produced the results, the
holdings source and its as-of date, so every figure in the thesis can be traced
back to the exact code that made it. Then copies the publishable artefacts into
the shared folder if config.SHARED is set.
"""
import shutil
import subprocess
import datetime
import sys
import config

PUBLISH = {
    "Output": ["coverage_tables.xlsx",
               "figures/fig1_field_coverage.png",
               "figures/fig2_dv_by_region.png",
               "README.txt"],
}


def _git(*args):
    try:
        return subprocess.run(["git", "-C", str(config.REPO), *args],
                              capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return "unknown"


def stamp():
    commit = _git("rev-parse", "HEAD")
    short = _git("rev-parse", "--short", "HEAD")
    dirty = _git("status", "--porcelain")
    asof = "unknown"
    p = config.OUTPUT_DIR / "holdings_asof.txt"
    if p.exists():
        asof = p.read_text().strip().replace("\n", " | ")

    txt = (
        "Feasibility pilot results\n"
        "=========================\n\n"
        f"Generated      : {datetime.date.today().isoformat()}\n"
        f"From commit    : {short}  ({commit})\n"
        f"Working tree   : {'DIRTY - uncommitted changes' if dirty else 'clean'}\n"
        f"Repository     : https://github.com/Ettikh/thesis-code\n\n"
        f"Holdings source: {asof}\n"
        "                 Vanguard VT, Portfolio composition -> Equity,\n"
        "                 captured from the VT-AdditionalFundData payload.\n\n"
        "Reproduce with 01_load_holdings.py through 05_coverage.py; see README.md.\n"
    )
    out = config.OUTPUT_DIR / "README.txt"
    out.write_text(txt)
    print(txt)
    if dirty:
        print("WARNING: uncommitted changes - commit before publishing so the\n"
              "         stamped hash actually describes these results.\n")
    return not dirty


def publish():
    if not config.SHARED:
        print("config.SHARED is None - nothing copied.\n"
              "Set it to the local path of the shared OneDrive folder, or copy\n"
              f"these by hand from {config.OUTPUT_DIR}:")
        for folder, files in PUBLISH.items():
            for f in files:
                print(f"  {folder}/  <-  {f}")
        return
    for folder, files in PUBLISH.items():
        dest = config.SHARED / folder
        dest.mkdir(parents=True, exist_ok=True)
        for f in files:
            src = config.OUTPUT_DIR / f
            if src.exists():
                shutil.copy2(src, dest / src.name)
                print(f"  {folder}/{src.name}")
            else:
                print(f"  MISSING {src}")


if __name__ == "__main__":
    clean = stamp()
    publish()
    sys.exit(0 if clean else 1)
