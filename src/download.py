"""Download NYC building footprints (with roof heights) from NYC OpenData.

Resilient + resumable: each page is fetched with retries/backoff and written to
data/_chunks/ as it arrives. If the connection drops (sleep, server reset),
just re-run main.py -- it skips pages already on disk and continues.
"""
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pandas as pd
import geopandas as gpd
from pathlib import Path

import config

HEIGHT_CANDIDATES = ["heightroof", "height_roof", "roof_height", "heightroo"]
CHUNK_DIR = config.DATA_DIR / "_chunks"
LIMIT = 10000  # Smaller limit prevents 'Connection reset by peer'

def _session():
    s = requests.Session()
    retry = Retry(total=5, backoff_factor=2.0,
                  status_forcelist=[429, 500, 502, 503, 504],
                  allowed_methods=["GET"])
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s

def _find_height_col(cols):
    for candidate in HEIGHT_CANDIDATES:
        if candidate in cols:
            return candidate
    raise ValueError(f"Could not find roof height column. Available: {cols}")

def fetch_buildings():
    """Fetches all NYC building footprints page-by-page, resuming if interrupted."""
    CHUNK_DIR.mkdir(parents=True, exist_ok=True)
    session = _session()
    
    # Active direct dataset endpoint for NYC Building Footprints
    base_url = "https://data.cityofnewyork.us/resource/5zhs-2jue.json"
    
    offset = 0
    page = 0
    
    print("Starting/resuming NYC building footprints download...")
    
    while True:
        chunk_file = CHUNK_DIR / f"chunk_{page}.parquet"
        
        if chunk_file.exists():
            print(f"Skipping page {page} (already downloaded).")
            offset += LIMIT
            page += 1
            continue
            
        print(f"Fetching page {page} (offset {offset})...")
        
        url = f"{base_url}?$limit={LIMIT}&$offset={offset}"
        try:
            response = session.get(url, timeout=60)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print(f"Error fetching page {page}: {e}. Retrying execution might fix this chunk.")
            raise e
        
        if not data or len(data) == 0:
            print("Reached the end of the dataset.")
            break
            
        df = pd.DataFrame(data)
        
        geom_col = 'the_geom' if 'the_geom' in df.columns else 'geometry'
        if geom_col not in df.columns:
            print(f"Warning: No geometry column found on page {page}, stopping fetch loop.")
            break

        # Socrata returns GeoJSON records as a dictionary item under 'the_geom'
        import shapely.geometry
        if isinstance(df[geom_col].iloc[0], dict):
            df['geometry'] = df[geom_col].apply(shapely.geometry.shape)
        else:
            # Fallback string parsing if returned as WKT text
            from shapely.wkt import loads
            df['geometry'] = df[geom_col].apply(loads)
            
        gdf = gpd.GeoDataFrame(df, geometry='geometry')
        gdf.to_parquet(chunk_file)
        
        offset += LIMIT
        page += 1
        time.sleep(0.5) # Throttling safety padding
        
    all_chunks = list(CHUNK_DIR.glob("chunk_*.parquet"))
    if not all_chunks:
        print("No data collected.")
        return None
        
    print(f"Combining {len(all_chunks)} downloaded chunks...")
    final_gdf = pd.concat([gpd.read_parquet(c) for c in all_chunks], ignore_index=True)
    
    # Explicitly define the baseline Coordinate Reference System (WGS84 lat/lon)
    final_gdf.crs = "EPSG:4326"
    
    height_col = _find_height_col(final_gdf.columns)
    final_gdf['roof_height'] = pd.to_numeric(final_gdf[height_col], errors='coerce')
    
    output_path = config.DATA_DIR / "nyc_buildings.parquet"
    final_gdf.to_parquet(output_path)
    print(f"Successfully saved combined data to {output_path}")
    
    return final_gdf

if __name__ == "__main__":
    fetch_buildings()