"""
Disaster Evacuation Planner
===========================
Uses real OpenStreetMap street data via OSMnx.
Algorithms: Dijkstra's + A* Search
Features: Hazard zones, multiple escape paths, risk-aware routing
"""

import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np
from math import radians, sin, cos, sqrt, atan2

# ─────────────────────────────────────────────
# CONFIG — Change these to any city you want
# ─────────────────────────────────────────────
CITY_NAME        = "Mumbai, Maharashtra, India"
DIST_RADIUS      = 5000
ORIGIN_COORDS    = (19.0390, 72.8519)   # Dharavi
DEST_COORDS      = (19.0596, 72.8295)   # Mahim station
DISASTER_CENTER  = (19.0480, 72.8400)   # mid-route flood zone
DISASTER_RADIUS_M= 500
DISASTER_LABEL   = "🌊 Flood Zone"
# ─────────────────────────────────────────────


def haversine(lat1, lon1, lat2, lon2):
    """Return distance in metres between two lat/lon points."""
    R = 6_371_000
    φ1, φ2 = radians(lat1), radians(lat2)
    dφ = radians(lat2 - lat1)
    dλ = radians(lon2 - lon1)
    a = sin(dφ/2)**2 + cos(φ1)*cos(φ2)*sin(dλ/2)**2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


def nearest_node(G, lat, lon):
    return ox.distance.nearest_nodes(G, lon, lat)


def mark_hazard_nodes(G, center_lat, center_lon, radius_m):
    """Return set of node IDs inside the disaster circle."""
    hazard = set()
    for node, data in G.nodes(data=True):
        d = haversine(data["y"], data["x"], center_lat, center_lon)
        if d <= radius_m:
            hazard.add(node)
    return hazard


def build_safe_graph(G, hazard_nodes):
    """Remove hazard nodes from a copy of the graph."""
    G_safe = G.copy()
    G_safe.remove_nodes_from([n for n in hazard_nodes if n in G_safe])
    return G_safe


def route_length_km(G, route):
    total = sum(
        G[u][v][0].get("length", 0)
        for u, v in zip(route[:-1], route[1:])
    )
    return total / 1000


def get_route_coords(G, route):
    lats = [G.nodes[n]["y"] for n in route]
    lons = [G.nodes[n]["x"] for n in route]
    return lats, lons


# ═══════════════════════════════════════════════
#  STEP 1 — Download real street network
# ═══════════════════════════════════════════════
print("\n" + "="*55)
print("  DISASTER EVACUATION PLANNER")
print("="*55)
print(f"\n[1/5] Downloading street network for: {CITY_NAME}")
print("      (this may take 30–60 s on first run …)")

G = ox.graph_from_point(
    (ORIGIN_COORDS[0], ORIGIN_COORDS[1]),
    dist=DIST_RADIUS,
    network_type="drive",
    simplify=True,
)
G = ox.add_edge_speeds(G)
G = ox.add_edge_travel_times(G)

print(f"      ✓  {G.number_of_nodes():,} nodes  |  {G.number_of_edges():,} edges downloaded")

# ═══════════════════════════════════════════════
#  STEP 2 — Find hazard nodes
# ═══════════════════════════════════════════════
print(f"\n[2/5] Marking disaster zone …")
hazard_nodes = mark_hazard_nodes(G, *DISASTER_CENTER, DISASTER_RADIUS_M)
print(f"      ✓  {len(hazard_nodes)} road nodes inside the {DISASTER_RADIUS_M} m danger zone")

# Snap user coords to nearest graph nodes
orig_node = nearest_node(G, *ORIGIN_COORDS)
dest_node = nearest_node(G, *DEST_COORDS)

# ═══════════════════════════════════════════════
#  STEP 3 — Normal route (Dijkstra / no hazard)
# ═══════════════════════════════════════════════
print("\n[3/5] Calculating NORMAL route (Dijkstra, no hazard) …")
try:
    normal_route = nx.shortest_path(G, orig_node, dest_node, weight="travel_time")
    normal_len   = route_length_km(G, normal_route)
    print(f"      ✓  Normal route: {len(normal_route)} nodes | {normal_len:.2f} km")
except nx.NetworkXNoPath:
    normal_route = None
    print("      ✗  No normal route found (check coords)")

# ═══════════════════════════════════════════════
#  STEP 4 — Safe route (A* on disaster-free graph)
# ═══════════════════════════════════════════════
print("\n[4/5] Calculating SAFE route (A* avoiding disaster zone) …")
G_safe    = build_safe_graph(G, hazard_nodes)

# A* heuristic: straight-line distance in km (Haversine)
def astar_heuristic(u, v):
    uy, ux = G_safe.nodes[u]["y"], G_safe.nodes[u]["x"]
    vy, vx = G_safe.nodes[v]["y"], G_safe.nodes[v]["x"]
    return haversine(uy, ux, vy, vx)

try:
    # Map dest/orig to safe graph (they might be removed if inside hazard)
    safe_orig = orig_node if orig_node in G_safe else nearest_node(G_safe, *ORIGIN_COORDS)
    safe_dest = dest_node if dest_node in G_safe else nearest_node(G_safe, *DEST_COORDS)

    safe_route = nx.astar_path(
        G_safe, safe_orig, safe_dest,
        heuristic=astar_heuristic,
        weight="travel_time"
    )
    safe_len = route_length_km(G_safe, safe_route)
    detour_pct = ((safe_len - normal_len) / normal_len * 100) if normal_route else 0
    print(f"      ✓  Safe route:   {len(safe_route)} nodes | {safe_len:.2f} km  (+{detour_pct:.1f}% detour)")
except nx.NetworkXNoPath:
    safe_route = None
    print("      ✗  No safe route found — try expanding DIST_RADIUS")

# ═══════════════════════════════════════════════
#  STEP 5 — Plot
# ═══════════════════════════════════════════════
print("\n[5/5] Rendering map …")

fig, ax = ox.plot_graph(
    G,
    figsize=(14, 14),
    bgcolor="#0f1117",
    node_size=0,
    edge_color="#2a2d3a",
    edge_linewidth=0.4,
    show=False,
    close=False,
)

# ── Draw disaster circle ──
circle = plt.Circle(
    (DISASTER_CENTER[1], DISASTER_CENTER[0]),   # lon, lat
    DISASTER_RADIUS_M / 111_139,                 # degrees approx
    color="#ff4444", alpha=0.25, zorder=3,
    transform=ax.transData
)
ax.add_patch(circle)
circle_edge = plt.Circle(
    (DISASTER_CENTER[1], DISASTER_CENTER[0]),
    DISASTER_RADIUS_M / 111_139,
    color="#ff4444", alpha=0.8, fill=False,
    linewidth=2, linestyle="--", zorder=4,
    transform=ax.transData
)
ax.add_patch(circle_edge)

# ── Draw hazard nodes ──
haz_lats = [G.nodes[n]["y"] for n in hazard_nodes if n in G.nodes]
haz_lons = [G.nodes[n]["x"] for n in hazard_nodes if n in G.nodes]
ax.scatter(haz_lons, haz_lats, c="#ff6b6b", s=6, zorder=5, alpha=0.6)

# ── Draw normal route ──
if normal_route:
    n_lats, n_lons = get_route_coords(G, normal_route)
    ax.plot(n_lons, n_lats, color="#f0a500", linewidth=3.5,
            alpha=0.75, zorder=6, label="Normal Route (Dijkstra)")

# ── Draw safe route ──
if safe_route:
    s_lats, s_lons = get_route_coords(G_safe, safe_route)
    ax.plot(s_lons, s_lats, color="#00e676", linewidth=4,
            alpha=0.95, zorder=7, label="Safe Route (A*)")

# ── Markers: Origin & Destination ──
ax.scatter([ORIGIN_COORDS[1]], [ORIGIN_COORDS[0]],
           c="#00b0ff", s=200, zorder=10, marker="^", edgecolors="white", linewidths=1.5)
ax.scatter([DEST_COORDS[1]], [DEST_COORDS[0]],
           c="#69ff47", s=200, zorder=10, marker="*", edgecolors="white", linewidths=1.5)
ax.scatter([DISASTER_CENTER[1]], [DISASTER_CENTER[0]],
           c="#ff1744", s=250, zorder=10, marker="X", edgecolors="white", linewidths=1.5)

# ── Annotations ──
ax.annotate("▲ START", xy=(ORIGIN_COORDS[1], ORIGIN_COORDS[0]),
            fontsize=9, color="#00b0ff", fontweight="bold",
            xytext=(8, 8), textcoords="offset points")
ax.annotate("★ SAFE ZONE", xy=(DEST_COORDS[1], DEST_COORDS[0]),
            fontsize=9, color="#69ff47", fontweight="bold",
            xytext=(8, 8), textcoords="offset points")
ax.annotate(f"✖ {DISASTER_LABEL}", xy=(DISASTER_CENTER[1], DISASTER_CENTER[0]),
            fontsize=9, color="#ff4444", fontweight="bold",
            xytext=(8, -18), textcoords="offset points")

# ── Legend ──
legend_elements = [
    Line2D([0], [0], color="#f0a500", linewidth=3, label=f"Normal Route — {normal_len:.2f} km" if normal_route else "Normal Route"),
    Line2D([0], [0], color="#00e676", linewidth=3, label=f"Safe Route (A*) — {safe_len:.2f} km (+{detour_pct:.1f}%)" if safe_route else "Safe Route (A*)"),
    mpatches.Patch(facecolor="#ff444440", edgecolor="#ff4444", linestyle="--", label=f"Disaster Zone ({DISASTER_RADIUS_M} m radius)"),
    Line2D([0], [0], marker="^", color="w", markerfacecolor="#00b0ff", markersize=10, label="Evacuation Start"),
    Line2D([0], [0], marker="*", color="w", markerfacecolor="#69ff47", markersize=12, label="Safe Destination"),
]
ax.legend(handles=legend_elements, loc="upper left",
          facecolor="#1a1d27", edgecolor="#444", labelcolor="white",
          fontsize=9, framealpha=0.9)

# ── Title ──
ax.set_title(
    f"Disaster Evacuation Planner — {CITY_NAME}\n"
    f"Normal (Dijkstra): {normal_len:.2f} km  |  Safe A*: {safe_len:.2f} km  |  Detour: +{detour_pct:.1f}%",
    fontsize=12, color="white", pad=14,
    fontfamily="monospace"
)

out_path = "evacuation_map.png"
plt.savefig(out_path, dpi=180, bbox_inches="tight", facecolor="#0f1117")
plt.show()

print(f"\n✅  Map saved → {out_path}")
print("\n" + "─"*55)
print("  SUMMARY")
print("─"*55)
print(f"  City          : {CITY_NAME}")
print(f"  Normal route  : {normal_len:.2f} km  ({len(normal_route)} waypoints)")
print(f"  Safe route    : {safe_len:.2f} km  ({len(safe_route)} waypoints)")
print(f"  Extra detour  : +{detour_pct:.1f}%")
print(f"  Hazard nodes  : {len(hazard_nodes)} removed from graph")
print(f"  Algorithms    : Dijkstra (normal) | A* (safe)")
print("─"*55 + "\n")
