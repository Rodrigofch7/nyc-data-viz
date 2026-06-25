"""Project configuration. Edit the CBD anchor / params and re-run."""
from pathlib import Path

# --- Data source (NYC OpenData / Socrata) ---
DATASET_ID = "5zhs-2jue"            # NYC Building Footprints (polygons + heightroof).
SOCRATA_DOMAIN = "data.cityofnewyork.us"  # Alt dataset id if this 404s: "5zhs-2jue"
PAGE_SIZE = 50000                   # Socrata max rows per request

# --- CBD anchor: the point all distances are measured from ---
# Default = Empire State Building (Midtown core). Swap and re-run to compare.
CBD_LAT, CBD_LON = 40.748817, -73.985428
# Alternatives:
#   Grand Central:           40.752726, -73.977229
#   One World Trade / FiDi:  40.713054, -74.013228   (Lower Manhattan core)
#   City Hall (historic):    40.712772, -74.006058

# --- Analysis params ---
RING_WIDTH_KM = 1.0
MAX_DISTANCE_KM = 30.0
METRIC_CRS = "EPSG:32618"           # UTM 18N (meters) — good for NYC distance/area
FT_TO_M = 0.3048
MIN_HEIGHT_FT = 1.0
MAX_HEIGHT_FT = 2000.0              # drop obvious data errors above plausible max

# --- Paths ---
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
CACHE = DATA_DIR / "nyc_buildings.parquet"
DATA_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)
