"""
Carte de localisation du Beauvaisis pour le memoire MIR
========================================================
- Fond : CartoDB Positron (gris tres attenue)
- Hydrographie : OpenStreetMap (Overpass API)
- Limites departementales : France-GeoJSON
- 143 stations Hub'Eau en points teal neutres
- Cercle pointille 40 km autour de Beauvais
- Beauvais : etoile noire + label
- Echelle 10 km, fleche du Nord, legende
- Projection : RGF93 / Lambert-93 (EPSG:2154)
- Export : output/carte_beauvaisis_hydro.png (1800x1200, 200 dpi)
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # backend non-interactif (pas besoin de Tk)

import contextily as cx
import geopandas as gpd
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Patch, RegularPolygon
from matplotlib_scalebar.scalebar import ScaleBar
from shapely.geometry import LineString, Point, box

# =============================================================================
# Parametres
# =============================================================================
ROOT = Path(__file__).resolve().parents[2]
STATIONS_CSV = ROOT / "data" / "raw" / "stations_beauvaisis.csv"
MASTER_CSV = ROOT / "data" / "processed" / "master_table.csv"
OUT_PNG = ROOT / "output" / "carte_beauvaisis_hydro.png"
CACHE_DIR = ROOT / "data" / "raw" / "_cache_carte"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "VisEauOise/1.0 (memoire MIR; contact: artdesrotours@gmail.com)"

BEAUVAIS_LON, BEAUVAIS_LAT = 2.0833, 49.4333
RAYON_M = 40_000
MARGE_M = 6_000  # marge de cadrage autour du cercle 40 km

CRS_WGS = "EPSG:4326"
CRS_L93 = "EPSG:2154"

# Charte graphique
COL_RIVER = "#3BA9C9"
COL_STATION = "#0E5C6F"
COL_TEXT = "#1A2932"
COL_DEPT = "#7A8794"
FONT = "DejaVu Sans"

# =============================================================================
# 1. Stations Hub'Eau
# =============================================================================
print("[1/5] Chargement des 143 stations Hub'Eau (master_table)...")
df_master = pd.read_csv(
    MASTER_CSV,
    usecols=["code_station", "libelle_station", "latitude", "longitude"],
    dtype={"code_station": str},
)
# Une ligne par station, on prend les coords medianes (robuste si doublons d'arrondis)
df = (
    df_master.dropna(subset=["latitude", "longitude"])
    .groupby("code_station", as_index=False)
    .agg(
        libelle_station=("libelle_station", "first"),
        latitude=("latitude", "median"),
        longitude=("longitude", "median"),
    )
)
stations = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
    crs=CRS_WGS,
).to_crs(CRS_L93)
print(f"      {len(stations)} stations chargees depuis master_table")

# =============================================================================
# 2. Beauvais + zone d'etude
# =============================================================================
print("[2/5] Construction du centre + zone d'etude 40 km...")
beauvais = gpd.GeoDataFrame(
    {"nom": ["Beauvais"]},
    geometry=[Point(BEAUVAIS_LON, BEAUVAIS_LAT)],
    crs=CRS_WGS,
).to_crs(CRS_L93)

zone_etude = beauvais.copy()
zone_etude["geometry"] = beauvais.buffer(RAYON_M)

bx, by = beauvais.geometry.iloc[0].x, beauvais.geometry.iloc[0].y
xmin = bx - (RAYON_M + MARGE_M)
xmax = bx + (RAYON_M + MARGE_M)
ymin = by - (RAYON_M + MARGE_M)
ymax = by + (RAYON_M + MARGE_M)
emprise_l93 = box(xmin, ymin, xmax, ymax)
emprise_wgs = (
    gpd.GeoDataFrame(geometry=[emprise_l93], crs=CRS_L93).to_crs(CRS_WGS).geometry.iloc[0]
)
w, s, e, n = emprise_wgs.bounds

# =============================================================================
# 3. Hydrographie via Overpass (cache 24h)
# =============================================================================
print("[3/5] Recuperation des cours d'eau (OpenStreetMap)...")
cache_rivers = CACHE_DIR / "rivers_osm.geojson"
if cache_rivers.exists():
    print(f"      cache hit -> {cache_rivers.name}")
    rivers = gpd.read_file(cache_rivers).to_crs(CRS_L93)
else:
    overpass_endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.openstreetmap.fr/api/interpreter",
    ]
    query = f"""
    [out:json][timeout:90];
    (
      way["waterway"="river"]({s},{w},{n},{e});
      way["waterway"="canal"]({s},{w},{n},{e});
      way["waterway"="stream"]["name"]({s},{w},{n},{e});
    );
    out geom;
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    elements = None
    last_err: Exception | None = None
    for url in overpass_endpoints:
        try:
            print(f"      tentative -> {url}")
            r = requests.post(url, data={"data": query}, headers=headers, timeout=120)
            r.raise_for_status()
            elements = r.json().get("elements", [])
            print(f"      OK ({len(elements)} elements)")
            break
        except Exception as exc:
            last_err = exc
            print(f"      KO ({exc}); on essaie le suivant")
    if elements is None:
        raise RuntimeError(f"Tous les endpoints Overpass ont echoue : {last_err}")
    feats = []
    for el in elements:
        coords = [(p["lon"], p["lat"]) for p in el.get("geometry", [])]
        if len(coords) < 2:
            continue
        tags = el.get("tags", {})
        feats.append(
            {
                "geometry": LineString(coords),
                "name": tags.get("name", ""),
                "waterway": tags.get("waterway", ""),
            }
        )
    rivers = gpd.GeoDataFrame(feats, crs=CRS_WGS)
    rivers.to_file(cache_rivers, driver="GeoJSON")
    print(f"      {len(rivers)} polylignes recuperees, cachees -> {cache_rivers.name}")
    rivers = rivers.to_crs(CRS_L93)

# Clip sur emprise
rivers = gpd.clip(rivers, box(xmin, ymin, xmax, ymax))

# Largeur de trait selon hierarchie
def river_width(row) -> float:
    name = (row.get("name") or "").lower()
    wt = row.get("waterway", "")
    if any(k in name for k in ["oise", "thérain", "therain"]):
        return 2.0
    if any(k in name for k in ["avelon", "brèche", "breche", "epte", "esches"]):
        return 1.4
    if wt == "river":
        return 1.0
    if wt == "canal":
        return 1.0
    return 0.5

rivers["lw"] = rivers.apply(river_width, axis=1)

# =============================================================================
# 4. Limites departementales (France-GeoJSON)
# =============================================================================
print("[4/5] Telechargement des limites departementales...")
cache_dept = CACHE_DIR / "departements.geojson"
if not cache_dept.exists():
    url = "https://france-geojson.gregoiredavid.fr/repo/departements.geojson"
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    cache_dept.write_bytes(r.content)

depts_all = gpd.read_file(cache_dept)
# On garde les departements qui touchent l'emprise
depts = depts_all.to_crs(CRS_L93)
depts = depts[depts.intersects(box(xmin, ymin, xmax, ymax))].copy()
print(f"      {len(depts)} departements dans l'emprise")

# =============================================================================
# 5. Mise en page
# =============================================================================
print("[5/5] Generation de la figure...")

plt.rcParams.update(
    {
        "font.family": FONT,
        "font.size": 10,
        "text.color": COL_TEXT,
        "axes.edgecolor": COL_TEXT,
        "axes.labelcolor": COL_TEXT,
        "xtick.color": COL_TEXT,
        "ytick.color": COL_TEXT,
    }
)

# 1800x1200 px @ 200 dpi <=> 9 x 6 inches
fig, ax = plt.subplots(figsize=(9, 6), dpi=200, facecolor="white")

# Fond carto gris attenue
ax.set_xlim(xmin, xmax)
ax.set_ylim(ymin, ymax)
ax.set_aspect("equal")

try:
    cx.add_basemap(
        ax,
        crs=CRS_L93,
        source=cx.providers.CartoDB.PositronNoLabels,
        attribution=False,
        zoom=10,
    )
except Exception as exc:
    print(f"      [warn] basemap KO ({exc}), fond blanc utilise")

# Limites departementales
depts.boundary.plot(
    ax=ax,
    color=COL_DEPT,
    linewidth=0.6,
    linestyle=(0, (4, 2)),
    zorder=2,
)

# Cours d'eau
for lw, sub in rivers.groupby("lw"):
    sub.plot(ax=ax, color=COL_RIVER, linewidth=lw, alpha=0.95, zorder=3)

# Cercle 40 km (pointille)
circle = Circle(
    (bx, by),
    RAYON_M,
    fill=False,
    edgecolor=COL_TEXT,
    linewidth=1.1,
    linestyle=(0, (5, 3)),
    zorder=4,
)
ax.add_patch(circle)

# Stations (points neutres)
stations.plot(
    ax=ax,
    color=COL_STATION,
    edgecolor="white",
    linewidth=0.6,
    markersize=22,
    zorder=5,
)

# Beauvais : etoile noire + label
ax.scatter(
    [bx],
    [by],
    marker="*",
    s=260,
    facecolor=COL_TEXT,
    edgecolor="white",
    linewidth=0.9,
    zorder=6,
)
ax.annotate(
    "Beauvais",
    xy=(bx, by),
    xytext=(12, 9),
    textcoords="offset points",
    fontsize=12,
    fontweight="bold",
    color=COL_TEXT,
    path_effects=[pe.withStroke(linewidth=3.0, foreground="white")],
    zorder=7,
)

# Labels grandes rivieres (Oise, Therain) - petite touche editoriale
labelled = set()
for _, row in rivers.iterrows():
    name = (row.get("name") or "").strip()
    key = name.lower()
    if key in labelled:
        continue
    if not any(k in key for k in ["oise", "thérain", "therain", "avelon"]):
        continue
    line = row.geometry
    if line.is_empty:
        continue
    pt = line.interpolate(0.5, normalized=True)
    ax.annotate(
        name,
        xy=(pt.x, pt.y),
        fontsize=8.5,
        fontstyle="italic",
        fontweight="bold",
        color="#0F6478",
        ha="center",
        path_effects=[pe.withStroke(linewidth=2.4, foreground="white")],
        zorder=6,
    )
    labelled.add(key)

# Nettoyage axes
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_edgecolor(COL_TEXT)
    spine.set_linewidth(0.8)

# Echelle (10 km)
ax.add_artist(
    ScaleBar(
        1,
        units="m",
        location="lower left",
        length_fraction=0.18,
        scale_loc="bottom",
        box_color="white",
        box_alpha=0.85,
        color=COL_TEXT,
        font_properties={"family": FONT, "size": 9},
        fixed_value=10,
        fixed_units="km",
        border_pad=0.6,
    )
)

# Fleche du Nord (en haut a droite)
def draw_north_arrow(ax, x_frac=0.94, y_frac=0.93, size=0.05):
    trans = ax.transAxes
    tip = (x_frac, y_frac)
    base_l = (x_frac - size * 0.45, y_frac - size * 1.4)
    base_r = (x_frac + size * 0.45, y_frac - size * 1.4)
    base_m = (x_frac, y_frac - size * 0.95)
    poly_l = plt.Polygon([tip, base_l, base_m], facecolor=COL_TEXT, edgecolor=COL_TEXT,
                         transform=trans, zorder=10)
    poly_r = plt.Polygon([tip, base_r, base_m], facecolor="white", edgecolor=COL_TEXT,
                         transform=trans, zorder=10, linewidth=0.8)
    ax.add_patch(poly_l)
    ax.add_patch(poly_r)
    ax.text(x_frac, y_frac + 0.018, "N", transform=trans,
            ha="center", va="bottom", fontsize=11, fontweight="bold", color=COL_TEXT,
            zorder=10)

draw_north_arrow(ax)

# Legende
legend_handles = [
    Line2D([0], [0], color=COL_RIVER, linewidth=1.6, label="Cours d'eau"),
    Line2D([0], [0], marker="o", color="none", markerfacecolor=COL_STATION,
           markeredgecolor="white", markersize=8, label="Station de mesure (Hub'Eau)"),
    Line2D([0], [0], marker="*", color="none", markerfacecolor=COL_TEXT,
           markeredgecolor="white", markersize=14, label="Beauvais (ville centre)"),
    Line2D([0], [0], color=COL_TEXT, linewidth=1.1, linestyle=(0, (5, 3)),
           label="Zone d'etude (rayon 40 km)"),
    Line2D([0], [0], color=COL_DEPT, linewidth=0.8, linestyle=(0, (4, 2)),
           label="Limite departementale"),
]
leg = ax.legend(
    handles=legend_handles,
    loc="lower right",
    frameon=True,
    framealpha=0.93,
    edgecolor=COL_TEXT,
    fontsize=8.5,
    title="Legende",
    title_fontsize=9,
    borderpad=0.8,
)
leg.get_title().set_color(COL_TEXT)
leg.get_frame().set_linewidth(0.6)

# Titre
fig.suptitle(
    "Localisation des 143 stations Hub'Eau du Beauvaisis",
    fontsize=13,
    fontweight="bold",
    color=COL_TEXT,
    y=0.97,
)
ax.set_title(
    "Centre : Beauvais (Oise)  -  Projection RGF93 / Lambert-93 (EPSG:2154)",
    fontsize=9,
    color=COL_TEXT,
    pad=6,
)

# Attribution discrete
fig.text(
    0.01, 0.012,
    "Sources : Hub'Eau (Eau France) - OpenStreetMap (cours d'eau) - "
    "France-GeoJSON (limites administratives) - Fond CartoDB Positron",
    fontsize=6.5,
    color="#5A6B78",
)

OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
# Pas de bbox_inches="tight" pour garder pile 1800x1200 px
fig.savefig(
    OUT_PNG,
    dpi=200,
    facecolor="white",
)
plt.close(fig)

print(f"\nOK -> {OUT_PNG}")
print(f"     ({OUT_PNG.stat().st_size/1024:.0f} ko)")
