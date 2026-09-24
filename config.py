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

HOLDINGS_FILE = INPUT_DIR / HOLDINGS_FILENAME

# Pilot design
RANDOM_SEED    = 20260920
N_RANDOM       = 50    # sample A - as promised to Pavlo
N_STRATIFIED   = 200   # sample B - region x size, reflects the real universe
REQUEST_PAUSE  = 0.6   # seconds between Yahoo calls

for _d in (OUTPUT_DIR, CACHE_DIR, FIG_DIR, MAPPING_DIR):
    _d.mkdir(parents=True, exist_ok=True)
