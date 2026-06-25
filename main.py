"""Run the full pipeline: download -> analyse -> plot.

    python main.py

Re-run after editing config.py (e.g. a different CBD anchor) — the building
download is cached, so only the analysis/plot steps repeat.
"""
from src.download import fetch_buildings
from src.analysis import prepare, ring_stats
from src.plot import make_figure


def main():
    gdf = fetch_buildings()
    gdf, cbd = prepare(gdf)
    stats = ring_stats(gdf)

    print("\nHeight gradient by ring:")
    print(stats.to_string(index=False))

    make_figure(gdf, stats, cbd)


if __name__ == "__main__":
    main()
