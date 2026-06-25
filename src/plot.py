"""Render the headline figure: a building-height map (left) beside the
height-vs-distance gradient (right).

Optimized for high-contrast presentation, clean typography, and intuitive labels.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import colors

import config

# Set this to True to render the map instantly using centroid points.
# Set to False to draw full polygon footprints (takes a few minutes).
POINT_MODE = True  


def make_figure(gdf, stats, cbd):
    # Establish a high-contrast dark theme baseline
    plt.style.use("dark_background")
    
    # Increase base font sizes for immediate legibility
    plt.rcParams.update({
        "font.size": 11,
        "axes.labelsize": 13,
        "axes.titlesize": 16,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11
    })

    # 1. CREATE THE CANVAS
    fig, (axm, axg) = plt.subplots(
        1, 2, figsize=(22, 10), gridspec_kw={"width_ratios": [1.2, 1]}
    )
    fig.patch.set_facecolor("#0a0a0a")  # Deep charcoal black for pure contrast

    # ---------------- LEFT PANEL: GEOGRAPHIC MAP ----------------
    vmax = float(np.nanpercentile(gdf["height_m"], 98)) # Cap at 98th percentile to avoid outlier distortion
    norm = colors.Normalize(0, vmax)
    
    if POINT_MODE:
        print("Rendering map using high-contrast centroid points...")
        cent = gdf.geometry.centroid
        axm.scatter(cent.x, cent.y, c=gdf["height_m"], cmap="magma",
                    norm=norm, s=0.15, linewidths=0, alpha=0.7)
    else:
        print("Rendering map using full building footprints...")
        gdf.plot(ax=axm, column="height_m", cmap="magma", norm=norm,
                 linewidth=0, edgecolor='none', antialiased=False)

    # Concentric distance rings tied to the right-hand plot
    for r in range(5, int(config.MAX_DISTANCE_KM) + 1, 5):
        axm.add_patch(plt.Circle((cbd.x, cbd.y), r * 1000, fill=False,
                                 ec="#ffffff", lw=0.7, alpha=0.4, ls="--"))
        axm.text(cbd.x, cbd.y + (r * 1000) + 150, f"{r} km", color="#ffffff",
                 ha="center", va="bottom", fontsize=10, weight="bold", alpha=0.8)
                 
    # Draw a stark, glowing marker for Midtown Manhattan (CBD)
    axm.plot(cbd.x, cbd.y, "*", color="#00ffff", ms=20, mec="#ffffff", mew=1.5, zorder=5, label="Midtown CBD")

    axm.set_title("Where are NYC's Tallest Buildings?", pad=15, weight="bold", color="#ffffff")
    axm.set_axis_off()
    axm.set_aspect("equal")
    
    # Clean, isolated colorbar
    sm = plt.cm.ScalarMappable(cmap="magma", norm=norm)
    cb = fig.colorbar(sm, ax=axm, shrink=0.5, pad=0.02)
    cb.set_label("Building Height (Meters)", color="#ffffff", labelpad=10, weight="bold")
    cb.ax.tick_params(labelsize=10, colors="#ffffff")

    # ---------------- RIGHT PANEL: THE GRADIENT GRAPH ----------------
    axg.set_facecolor("#111111")  # Secondary container background for structural depth
    
    # Line 1: Mean Height (Stark Coral/Neon Red)
    axg.plot(stats["dist_mid_km"], stats["mean_height"], "-o",
             color="#ff5555", lw=3, ms=7, label="Average (Mean) Height", zorder=4)
             
    # Line 2: Median Height (Electric Cyan)
    axg.plot(stats["dist_mid_km"], stats["median_height"], "-o",
             color="#00ffcc", lw=3, ms=7, label="Typical (Median) Height", zorder=4)
             
    axg.set_xlabel("Distance from Midtown Manhattan (Kilometers)", labelpad=12, color="#ffffff", weight="bold")
    axg.set_ylabel("Building Height (Meters)", labelpad=12, color="#ffffff", weight="bold")
    axg.set_title("How Building Heights Drop with Distance", pad=15, weight="bold", color="#ffffff")
    axg.set_xlim(0, config.MAX_DISTANCE_KM)
    axg.set_ylim(0, float(stats["mean_height"].max()) * 1.1)  # Dynamic headroom padding
    
    axg.grid(True, color="#444444", alpha=0.5, linestyle=":")
    
    # Legend with strong background bounding box
    axg.legend(loc="upper right", framealpha=0.9, facecolor="#222222", edgecolor="#444444")
    axg.tick_params(colors="#ffffff")

    # BACKGROUND BARS: Volumetric Density (Total Count per Ring)
    axc = axg.twinx()
    axc.bar(stats["dist_mid_km"], stats["count"], width=0.75,
            color="#ffffff", alpha=0.08, zorder=1, label="Building Volume")
            
    # FIXED: Replaced rotation=275 with clean, default vertical rotation (90) and adjusted padding
    axc.set_ylabel("Total Number of Buildings inside Ring", color="#aaaaaa", labelpad=22, rotation=90, weight="bold")
    axc.tick_params(axis="y", colors="#aaaaaa")
    axc.set_ylim(bottom=0)

    # 2. SAVE AND EXPORT
    fig.tight_layout()
    
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = config.OUT_DIR / "nyc_verticalization.png"
    
    print("Exporting high-resolution display graphic...")
    fig.savefig(out, dpi=600, bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    print(f"Success! Saved beautiful figure -> {out}")
    
    return out
