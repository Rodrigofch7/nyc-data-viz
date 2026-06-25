"""Project buildings, measure distance to the CBD anchor, and aggregate
height statistics into concentric 1 km rings.
"""
import numpy as np
import geopandas as gpd
from shapely.geometry import Point

import config


def prepare(gdf: gpd.GeoDataFrame):
    """Reproject to a metric CRS, clean heights, compute distance-to-CBD (km)."""
    gdf = gdf.to_crs(config.METRIC_CRS).copy()

    h = gdf["roof_height"].astype(float)
    gdf = gdf[(h >= config.MIN_HEIGHT_FT) & (h <= config.MAX_HEIGHT_FT)].copy()
    gdf["height_m"] = gdf["roof_height"].astype(float) * config.FT_TO_M

    cbd = (
        gpd.GeoSeries([Point(config.CBD_LON, config.CBD_LAT)], crs="EPSG:4326")
        .to_crs(config.METRIC_CRS)
        .iloc[0]
    )
    gdf["dist_km"] = gdf.geometry.centroid.distance(cbd) / 1000.0
    return gdf, cbd


def ring_stats(gdf: gpd.GeoDataFrame):
    """Mean / median / p90 height and building count per 1 km ring."""
    gdf = gdf[gdf["dist_km"] <= config.MAX_DISTANCE_KM].copy()
    gdf["ring"] = np.floor(gdf["dist_km"] / config.RING_WIDTH_KM).astype(int)

    stats = (
        gdf.groupby("ring")["height_m"]
        .agg(
            mean_height="mean",
            median_height="median",
            p90_height=lambda s: s.quantile(0.90),
            count="count",
        )
        .reset_index()
    )
    stats["dist_mid_km"] = (
        stats["ring"] * config.RING_WIDTH_KM + config.RING_WIDTH_KM / 2.0
    )
    return stats
