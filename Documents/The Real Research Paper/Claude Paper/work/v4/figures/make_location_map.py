"""Location map of Buntun Bridge for the paper, drawn from OpenStreetMap data.

The data file is the one the mobile application carries (assets/www/data/buntun.json), fetched from the
OpenStreetMap API on 2026-11-28. Ways are stored as a flat list of latitude and longitude times 1e7.
The map is a plain local projection: metres east and north of the middle of the bridge.

Run:  python make_location_map.py      (needs matplotlib)
Output: out/fig_location_map.png (300 dpi) and out/fig_location_map.svg
"""
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Polygon
from matplotlib.path import Path as MplPath

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = HERE.parents[5]
SITE_FILE = REPO / "Code Files" / "Claude Build" / "android_app" / "app" / "src" / "main" / "assets" / "www" / "data" / "buntun.json"
BRIDGE_ROAD_WAY = 29170545          # the road way tagged bridge=yes (wikidata Q2397585, Buntun Bridge)

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "Arial"

ROAD_WIDTHS = {"trunk": 1.5, "trunk_link": 1.0, "secondary": 1.2, "tertiary": 0.9, "unclassified": 0.6,
               "residential": 0.45, "service": 0.3, "track": 0.3}


def pairs(flat):
    return [(flat[index] / 1e7, flat[index + 1] / 1e7) for index in range(0, len(flat), 2)]


def draw(half_width=1500.0, half_height=1080.0, width_in=6.0):
    site = json.loads(SITE_FILE.read_text(encoding="utf-8"))
    lat0, lon0 = site["about"]["lat"], site["about"]["lon"]
    metres_per_degree_lat = 110574.0
    metres_per_degree_lon = 111320.0 * math.cos(math.radians(lat0))

    def to_metres(point):
        return ((point[1] - lon0) * metres_per_degree_lon, (point[0] - lat0) * metres_per_degree_lat)

    figure = plt.figure(figsize=(width_in, width_in * half_height / half_width))
    axes = figure.add_axes([0, 0, 1, 1])
    axes.set_xlim(-half_width, half_width)
    axes.set_ylim(-half_height, half_height)
    axes.set_aspect("equal")
    axes.axis("off")

    # The river is a multipolygon: its two "outer" ways are the west bank (south to north) and the east bank
    # (north to south). Joined end to end they close the water area; the join lies far outside the map.
    river = next(relation for relation in site["relations"] if relation["t"].get("water") == "river")
    outers = [pairs(member["l"]) for member in river["m"] if member["r"] == "outer"]
    ring = [to_metres(point) for point in outers[0] + outers[1]]
    vertices = list(ring) + [ring[0]]
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(ring) - 1) + [MplPath.CLOSEPOLY]
    for member in river["m"]:
        if member["r"] != "inner":
            continue
        island = [to_metres(point) for point in pairs(member["l"])]
        vertices += island
        codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(island) - 2) + [MplPath.CLOSEPOLY]
    axes.add_patch(PathPatch(MplPath(vertices, codes), facecolor="#d4d4d4", edgecolor="#7a7a7a", linewidth=0.5, zorder=1))

    bridge = None
    for way in site["ways"]:
        tags = way["t"]
        points = [to_metres(point) for point in pairs(way["l"])]
        if "building" in tags and len(points) >= 4:
            axes.add_patch(Polygon(points, closed=True, facecolor="#8c8c8c", edgecolor="none", zorder=2))
        elif tags.get("highway") in ROAD_WIDTHS:
            axes.plot([p[0] for p in points], [p[1] for p in points], color="#4d4d4d",
                      linewidth=ROAD_WIDTHS[tags["highway"]], solid_capstyle="round", zorder=3)
            if way["i"] == BRIDGE_ROAD_WAY:
                bridge = points
    xs, ys = [p[0] for p in bridge], [p[1] for p in bridge]
    axes.plot(xs, ys, color="black", linewidth=3.4, solid_capstyle="butt", zorder=5)
    axes.plot(xs, ys, color="white", linewidth=0.8, solid_capstyle="butt", zorder=6, linestyle=(0, (2.0, 2.0)))

    label_box = {"facecolor": "white", "edgecolor": "none", "pad": 1.6, "alpha": 0.88}
    axes.text(205, -560, "Cagayan River", fontsize=9, fontstyle="italic", rotation=66, ha="center", va="center",
              color="#303030", zorder=7)
    axes.annotate("Buntun Bridge", xy=(-250, 36), xytext=(-470, 330), fontsize=9, fontweight="bold", ha="center",
                  va="center", zorder=8, bbox=label_box,
                  arrowprops={"arrowstyle": "-|>", "color": "black", "linewidth": 0.8, "shrinkA": 2, "shrinkB": 2})
    axes.text(-1120, -700, "SOLANA\n(west bank)", fontsize=8.5, ha="center", va="center", zorder=8, bbox=label_box, linespacing=1.2)
    axes.text(1060, -520, "TUGUEGARAO CITY\n(east bank)", fontsize=8.5, ha="center", va="center", zorder=8, bbox=label_box, linespacing=1.2)
    axes.text(760, 115, "Barangay Buntun", fontsize=7.4, ha="center", va="center", zorder=8, bbox=label_box)
    axes.text(-900, 420, "Maddarulug", fontsize=7.4, ha="center", va="center", zorder=8, bbox=label_box)

    # scale bar of 500 m
    x0, y0 = -1400, -985
    axes.add_patch(plt.Rectangle((x0 - 40, y0 - 50), 590, 150, facecolor="white", edgecolor="none", alpha=0.9, zorder=8))
    axes.plot([x0, x0 + 500], [y0, y0], color="black", linewidth=1.4, zorder=9)
    for tick, label in ((0, "0"), (250, "250"), (500, "500 m")):
        axes.plot([x0 + tick, x0 + tick], [y0 - 14, y0 + 14], color="black", linewidth=1.0, zorder=9)
        axes.text(x0 + tick, y0 + 50, label, fontsize=7.4, ha="center", zorder=9)

    # north arrow
    xn, yn = 1380, 800
    axes.add_patch(plt.Rectangle((xn - 70, yn - 60), 140, 320, facecolor="white", edgecolor="none", alpha=0.9, zorder=8))
    axes.annotate("", xy=(xn, yn + 170), xytext=(xn, yn - 30),
                  arrowprops={"arrowstyle": "-|>", "color": "black", "linewidth": 1.2}, zorder=9)
    axes.text(xn, yn + 215, "N", fontsize=9, fontweight="bold", ha="center", va="center", zorder=9)

    axes.text(half_width - 15, -half_height + 15, "Map data \u00a9 OpenStreetMap contributors", fontsize=6.6, ha="right",
              va="bottom", zorder=9, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.9})
    axes.add_patch(plt.Rectangle((-half_width, -half_height), 2 * half_width, 2 * half_height, facecolor="none",
                                 edgecolor="black", linewidth=1.0, zorder=10))

    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / "fig_location_map.png"
    figure.savefig(png, dpi=300, facecolor="white")
    figure.savefig(OUT / "fig_location_map.svg", facecolor="white")
    plt.close(figure)
    length = math.hypot(xs[1] - xs[0], ys[1] - ys[0])
    return png, length


if __name__ == "__main__":
    path, length = draw()
    print(path, f"bridge way length on the map: {length:.1f} m")
