"""Single place to configure paths. Pavlo: set SHARED to your local copy of the
shared OneDrive folder, or leave it as None and drop the holdings file in data/."""
from pathlib import Path

REPO = Path(__file__).resolve().parent

# Local path to the shared OneDrive folder. None -> fall back to repo-local data/.
SHARED = None   # e.g. Path("/Users/anna.ettikh/Library/CloudStorage/OneDrive-Shared/Anna Ettikh BA Thesis Shared Folder")
# e.g. SHARED = Path("/Users/anna.ettikh/Library/CloudStorage/OneDrive-Shared/Anna Ettikh BA Thesis Shared Folder")

HOLDINGS_FILENAME = "vt_holdings.json"

INPUT_DIR  = (Path(SHARED) / "Input") if SHARED else (REPO / "data")
OUTPUT_DIR = REPO / "output"
CACHE_DIR  = REPO / "cache"
SEARCH_CACHE_DIR = REPO / "cache_search"
MAPPING_DIR = REPO / "mapping"   # symbol overrides/corrections/exclusions
FIG_DIR    = OUTPUT_DIR / "figures"
ANNUAL_CACHE_DIR = REPO / "cache_annual"   # step 15: annual statements
PRICE_CACHE_DIR  = REPO / "cache_prices"   # step 15: daily Close + FX

# Which financials the dependent variables use. Pavlo's call (open decision 1):
#   "annual" - FY2025 statements priced at the Q1 2026 average (design as specified)
#   "ttm"    - trailing twelve months to June 2026, priced at the 22 Sept 2026 pull
BASIS = "annual"
FY_WINDOW    = ("2025-01-01", "2025-12-31")   # "FY2025" = latest period ending in here
PRICE_WINDOW = ("2026-01-01", "2026-03-31")   # average daily Close over this window
REVENUE_CHECK = (1 / 3, 3)                    # FY2025 / TTM revenue outside this -> unit mismatch
MAX_DAILY_JUMP = 3.0                          # one-day price move above this -> broken series

# Sample definition (step 8). Reasons and costs: SAMPLE_DEFINITION.md.
MIN_FIRMS_PER_COUNTRY = 20        # D1; robustness slices at 10 and 30
ROBUST_MIN_FIRMS = (10, 30)
WINSOR = (0.01, 0.99)             # D3, within each estimation sample
EV_EXCLUDE = ("financials", "reits")   # D4: dropped from EV/Sales and EV/EBITDA only
TAIWAN = "exclude"                # D2, PROPOSED (Pavlo): no World Bank data; "exclude" or "keep"
                                  # ("keep" needs CPI + IMF WEO substitutes, not yet pulled)

HOLDINGS_FILE = INPUT_DIR / HOLDINGS_FILENAME

# Pilot design
RANDOM_SEED    = 20260920
N_RANDOM       = 50    # sample A - as promised to Pavlo
N_STRATIFIED   = 200   # sample B - region x size, reflects the real universe
REQUEST_PAUSE  = 0.6   # seconds between Yahoo calls

for _d in (OUTPUT_DIR, CACHE_DIR, FIG_DIR, MAPPING_DIR, ANNUAL_CACHE_DIR, PRICE_CACHE_DIR):
    _d.mkdir(parents=True, exist_ok=True)
