# 🚨 Disaster Evacuation Planner

A real-world DAA (Design & Analysis of Algorithms) project that uses
**Dijkstra's Algorithm** and **A\* Search** on live OpenStreetMap data
to find safe evacuation routes around disaster zones.

---

## 📁 Project Directory

```
disaster_evacuation_planner/
├── main.py              ← Full planner (run this)
├── requirements.txt     ← Python dependencies
└── README.md            ← This file
```

Output (generated on run):
```
disaster_evacuation_planner/
└── evacuation_map.png   ← Saved map image
```

---

## ⚙️ Algorithms Used

| Algorithm   | Where Used        | Purpose                              |
|-------------|-------------------|--------------------------------------|
| **Dijkstra**| Normal route      | Shortest path by travel time         |
| **A\***     | Safe route        | Fastest path avoiding hazard nodes   |

### Why A* for the safe route?
A* uses a **Haversine heuristic** (straight-line distance to goal) to
guide the search — it explores fewer nodes than Dijkstra while still
guaranteeing the optimal path on the disaster-free graph.

---

## 🌍 Data Sources

| Data          | Source            | How                          |
|---------------|-------------------|------------------------------|
| Street network| OpenStreetMap     | `osmnx.graph_from_point()`   |
| Disaster zone | Hardcoded (demo)  | lat/lon + radius in `main.py`|

---

## 🔧 Setup & Run

```bash
# 1. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the planner
python main.py
```

> First run downloads street data (~30–60 s). OSMnx caches it locally
> so subsequent runs are instant.

---

## 🎛️ Customisation

Open `main.py` and edit the **CONFIG** block at the top:

```python
CITY_NAME        = "Jodhpur, Rajasthan, India"
DIST_RADIUS      = 3000          # metres to download around origin

ORIGIN_COORDS    = (26.2975, 73.0190)   # evacuation start
DEST_COORDS      = (26.3191, 73.0568)   # safe zone

DISASTER_CENTER  = (26.3050, 73.0350)   # fire / flood centre
DISASTER_RADIUS_M= 600                   # danger radius in metres
DISASTER_LABEL   = "🔥 Fire / Flood Zone"
```

**Important:** Place `DISASTER_CENTER` somewhere between origin and
destination so the normal route passes through it — this forces a
visible re-route in the output map.

---

## 📊 What the Output Shows

The saved `evacuation_map.png` contains:

* 🟡 **Yellow line** — Normal route (Dijkstra, no hazard awareness)
* 🟢 **Green line**  — Safe route (A*, re-routed around disaster zone)
* 🔴 **Red circle** — Disaster zone (fire / flood area)
* 🔵 **Triangle**   — Evacuation start point
* ⭐ **Star**        — Safe destination / relief camp

---

## 🧠 Algorithm Complexity (for report)

| Algorithm  | Time Complexity         | Space |
|------------|------------------------|-------|
| Dijkstra   | O((V + E) log V)       | O(V)  |
| A\*        | O(b^d) best case       | O(V)  |

Where V = nodes, E = edges, b = branching factor, d = depth to goal.

A* is faster in practice because the heuristic prunes unnecessary paths.

---

## 📝 Sample Terminal Output

```
=======================================================
  DISASTER EVACUATION PLANNER
=======================================================

[1/5] Downloading street network for: Jodhpur, Rajasthan, India
      ✓  4,312 nodes  |  11,204 edges downloaded

[2/5] Marking disaster zone …
      ✓  38 road nodes inside the 600 m danger zone

[3/5] Calculating NORMAL route (Dijkstra, no hazard) …
      ✓  Normal route: 47 nodes | 4.21 km

[4/5] Calculating SAFE route (A* avoiding disaster zone) …
      ✓  Safe route:   63 nodes | 5.18 km  (+23.0% detour)

[5/5] Rendering map …

✅  Map saved → evacuation_map.png

-------------------------------------------------------
  SUMMARY
-------------------------------------------------------
  City          : Jodhpur, Rajasthan, India
  Normal route  : 4.21 km  (47 waypoints)
  Safe route    : 5.18 km  (63 waypoints)
  Extra detour  : +23.0%
  Hazard nodes  : 38 removed from graph
  Algorithms    : Dijkstra (normal) | A* (safe)
-------------------------------------------------------
```
## Made by:
   Devanshu Saini and Sania Chauhan (Chandigarh University)
