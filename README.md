# NYC Verticalization Gradient

Does the **monocentric city model** (Alonso–Muth–Mills bid-rent theory) show up
in real building data? Land near the Central Business District (CBD) is scarce
and expensive, so developers build *up* — meaning average building height should
**decline with distance from the CBD**. This repo tests that with NYC's ~1M
building footprints and their roof heights.

It produces one figure:

- **Left:** every NYC building, colored by roof height, with concentric distance
  rings drawn around the chosen CBD anchor.
- **Right:** mean and median building height in 1 km rings, from 0 to 30 km,
  with a faint bar series showing how many buildings fall in each ring.

## Data

NYC OpenData **Building Footprints** (polygons with `heightroof` in feet),
pulled live from the Socrata API and cached locally as GeoParquet.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

First run downloads ~1M features (a few minutes) and caches them in `data/`.
Later runs reuse the cache, so re-running after editing `config.py` is fast.
The figure lands in `outputs/nyc_verticalization.png`.

## Configure (`config.py`)

- `CBD_LAT/CBD_LON` — the anchor distances are measured from. Default is the
  Empire State Building (Midtown). Alternatives (FiDi, City Hall, Grand Central)
  are listed in comments — swap and re-run to compare gradients.
- `RING_WIDTH_KM`, `MAX_DISTANCE_KM` — ring resolution and reach.

## Reading the results (two caveats)

1. **NYC is bicentric.** Midtown and Lower Manhattan are both job cores ~6 km
   apart, so the gradient may plateau or bump across Manhattan instead of
   declining smoothly. Try the FiDi anchor to see how sensitive it is.
2. **Data ends at the city line.** Footprints cover only the five boroughs.
   Beyond ~20 km from Midtown, rings only clip the southern tip of Staten Island
   and the Rockaways (and a lot of each far ring is water), so those bins are
   sparse — watch the per-ring count bars. The clean signal lives in ~0–20 km.

## Structure

```
config.py          # anchor, params, paths
main.py            # download -> analyse -> plot
src/download.py    # Socrata fetch + cache
src/analysis.py    # projection, distance-to-CBD, ring aggregation
src/plot.py        # the side-by-side figure
```
