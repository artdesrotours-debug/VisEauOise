# -*- coding: utf-8 -*-
"""
VisEauOise -- 07_contexte_sig.py (v3)
Contexte spatial par station -- ArcGIS Pro 3.6

REPRISE : le script sauvegarde un checkpoint apres chaque etape.
Si ArcGIS plante ou le wifi coupe, relancez le script : il reprend
la ou il s'est arrete.

PROCEDURE :
  1. Ouvrir donneSIG.aprx dans ArcGIS Pro 3.6
  2. Verifier que ces couches sont dans la carte :
     - Sentinel-2 10m Land/Land Cover Time Series
     - Copernicus DEM GLO-30
  3. Time Slider sur 2023 pour la couche LULC
  4. Console Python : Analysis > Python
     exec(open(r"C:\\VisEauOise\\scripts\\07_contexte_sig.py", encoding="utf-8").read())
"""

import arcpy
import pandas as pd
import numpy as np
import os
import glob
import json
import logging

# -- CONFIG ---------------------------------------------------------------
BASE_DIR = r"C:\VisEauOise"
SIG_DIR  = os.path.join(BASE_DIR, "data", "sig", "sig_rasters")
RAW_DIR  = os.path.join(BASE_DIR, "data", "raw")
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")
GDB      = os.path.join(SIG_DIR, "donn\u00e9eSIG.gdb")

STATIONS_CSV = os.path.join(RAW_DIR, "stations_beauvaisis.csv")
SORTIE       = os.path.join(PROC_DIR, "stations_context.csv")
CHECKPOINT   = os.path.join(SIG_DIR, "_checkpoint_sig.json")

BUFFER_DIST  = "500 Meters"
EPSG_LAMBERT = 2154
MARGE_DEG    = 0.02  # ~2 km autour des stations

# -- Noms des couches Living Atlas (match partiel) ------------------------
LULC_LAYER_NAME = "Sentinel-2 10m Land"
DEM_LAYER_NAME  = "Copernicus DEM GLO-30"

# -- Fichiers locaux (auto-detection) ------------------------------------
LULC_LOCAL = os.path.join(SIG_DIR, "lulc_zone.tif")
DEM_LOCAL  = os.path.join(SIG_DIR, "dem_zone.tif")

for pat in ["ESA_WorldCover*.tif", "lulc*.tif", "LULC*.tif", "sentinel*.tif", "landcover*.tif"]:
    m = glob.glob(os.path.join(SIG_DIR, pat))
    if m: LULC_LOCAL = m[0]; break
for pat in ["EU_DEM*.tif", "dem*.tif", "DEM*.tif", "copernicus*.tif", "SRTM*.tif", "elevation*.tif"]:
    m = glob.glob(os.path.join(SIG_DIR, pat))
    if m: DEM_LOCAL = m[0]; break

# -- Geologie (fichier local ou WFS) -------------------------------------
GEOL_SHP = os.path.join(SIG_DIR, "geologie_brgm.shp")

# -- Classes LULC ESA WorldCover ------------------------------------------
LULC_CLASSES = {
    10: "Arbres",            20: "Arbustes",       30: "Prairies",
    40: "Cultures",          50: "Bati",           60: "Sol_nu",
    70: "Neige_glace",       80: "Eau_permanente", 90: "Zones_humides",
    95: "Mangroves",        100: "Mousse_lichen",
}

# -- LOGGING ---------------------------------------------------------------
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger("sig")

# -- CHECKPOINT SYSTEM -----------------------------------------------------
def load_checkpoint():
    """Charge l'etat d'avancement. Retourne un dict."""
    if os.path.exists(CHECKPOINT):
        try:
            with open(CHECKPOINT, "r") as f:
                cp = json.load(f)
            log.info(f"  Checkpoint trouve : etapes terminees = {cp.get('done', [])}")
            return cp
        except Exception:
            pass
    return {"done": []}

def save_checkpoint(cp):
    """Sauvegarde l'etat d'avancement."""
    with open(CHECKPOINT, "w") as f:
        json.dump(cp, f)

def step_done(cp, step_name):
    """Verifie si une etape est deja terminee."""
    return step_name in cp.get("done", [])

def mark_done(cp, step_name):
    """Marque une etape comme terminee."""
    if step_name not in cp["done"]:
        cp["done"].append(step_name)
    save_checkpoint(cp)
    log.info(f"  [checkpoint] {step_name} termine")


# -- INITIALISATION --------------------------------------------------------
arcpy.env.overwriteOutput = True

if arcpy.CheckExtension("Spatial") == "Available":
    arcpy.CheckOutExtension("Spatial")
    log.info("Licence Spatial Analyst OK")
else:
    raise RuntimeError("Licence Spatial Analyst requise")

os.makedirs(SIG_DIR, exist_ok=True)
os.makedirs(PROC_DIR, exist_ok=True)

if not arcpy.Exists(GDB):
    arcpy.management.CreateFileGDB(os.path.dirname(GDB), "donn\u00e9eSIG")
    log.info(f"Geodatabase creee : {GDB}")
else:
    log.info(f"Geodatabase existante : {GDB}")

cp = load_checkpoint()


# =====================================================================
# HELPERS
# =====================================================================

def trouver_raster(local_path, layer_name, description):
    """Cherche un raster : local d'abord, puis dans la carte."""
    if local_path and (os.path.exists(local_path) or arcpy.Exists(local_path)):
        log.info(f"  Source {description} : fichier local ({local_path})")
        return local_path

    try:
        aprx = arcpy.mp.ArcGISProject("CURRENT")
        map_obj = aprx.activeMap
        if map_obj:
            for lyr in map_obj.listLayers():
                if layer_name.lower() in lyr.name.lower():
                    log.info(f"  Source {description} : couche '{lyr.name}'")
                    return lyr
            # Lister les couches pour aider
            all_layers = [l.name for l in map_obj.listLayers()]
            log.info(f"  Couches dans la carte : {all_layers}")
    except Exception as e:
        log.debug(f"  Erreur recherche couche : {e}")

    log.warning(f"  {description} introuvable !")
    log.warning(f"    Local : {local_path}")
    log.warning(f"    Carte : cherche '{layer_name}'")
    return None


def clipper_raster(source, nom_sortie, description):
    """Clippe un raster sur la zone d'etude. Essaie 4 methodes."""
    sortie_tif = os.path.join(SIG_DIR, nom_sortie + ".tif")
    sortie_gdb = os.path.join(GDB, nom_sortie)

    # Deja fait ?
    if os.path.exists(sortie_tif):
        log.info(f"  {description} deja exporte : {sortie_tif}")
        return sortie_tif

    desc_emp = arcpy.Describe(emprise_wgs84)
    ext = desc_emp.extent
    rect = f"{ext.XMin} {ext.YMin} {ext.XMax} {ext.YMax}"

    # Methode 1 : ExportRaster
    try:
        log.info(f"  Export {description} sur la zone (peut prendre 1-2 min)...")
        arcpy.management.ExportRaster(
            in_raster=source,
            out_rasterdataset=sortie_tif,
            clipping_geometry="ClippingGeometry",
            processing_extent=emprise_wgs84,
        )
        if os.path.exists(sortie_tif):
            t = os.path.getsize(sortie_tif) / 1024 / 1024
            log.info(f"  OK {description} exporte ({t:.0f} Mo)")
            return sortie_tif
    except Exception as e1:
        log.debug(f"  ExportRaster echoue : {e1}")

    # Methode 2 : Clip Raster
    try:
        log.info(f"  Tentative Clip Raster...")
        arcpy.management.Clip(source, rect, sortie_tif,
                               in_template_dataset=emprise_wgs84,
                               clipping_geometry="ClippingGeometry")
        if os.path.exists(sortie_tif):
            t = os.path.getsize(sortie_tif) / 1024 / 1024
            log.info(f"  OK {description} clippe ({t:.0f} Mo)")
            return sortie_tif
    except Exception as e2:
        log.debug(f"  Clip echoue : {e2}")

    # Methode 3 : ExtractByMask
    try:
        log.info(f"  Tentative ExtractByMask...")
        result = arcpy.sa.ExtractByMask(source, emprise_l93)
        result.save(sortie_gdb)
        log.info(f"  OK {description} extrait")
        return sortie_gdb
    except Exception as e3:
        log.debug(f"  ExtractByMask echoue : {e3}")

    # Methode 4 : CopyRaster avec extent
    try:
        log.info(f"  Tentative CopyRaster...")
        arcpy.env.extent = ext
        arcpy.management.CopyRaster(source, sortie_tif)
        arcpy.env.extent = None
        if os.path.exists(sortie_tif):
            log.info(f"  OK {description} copie")
            return sortie_tif
    except Exception as e4:
        log.debug(f"  CopyRaster echoue : {e4}")

    log.error(f"  ECHEC : impossible de recuperer {description}")
    log.error(f"    Solution manuelle dans ArcGIS Pro :")
    log.error(f"      1. Zoomer sur le Beauvaisis")
    log.error(f"      2. Clic droit couche > Data > Export Raster")
    log.error(f"      3. Sauver dans : {sortie_tif}")
    log.error(f"      4. Relancez le script")
    return None


# =====================================================================
# ETAPE 0 : Emprise
# =====================================================================

emprise_wgs84 = os.path.join(GDB, "emprise_zone_wgs84")
emprise_l93   = os.path.join(GDB, "emprise_zone_l93")

if not step_done(cp, "emprise"):
    log.info("=" * 60)
    log.info("ETAPE 0 -- Emprise de la zone d'etude")
    log.info("=" * 60)

    df_stations = pd.read_csv(STATIONS_CSV)
    df_stations["latitude"]  = pd.to_numeric(df_stations["latitude"],  errors="coerce")
    df_stations["longitude"] = pd.to_numeric(df_stations["longitude"], errors="coerce")
    df_stations = df_stations.dropna(subset=["latitude", "longitude"])
    log.info(f"  {len(df_stations)} stations lues")

    lat_min = df_stations["latitude"].min()  - MARGE_DEG
    lat_max = df_stations["latitude"].max()  + MARGE_DEG
    lon_min = df_stations["longitude"].min() - MARGE_DEG
    lon_max = df_stations["longitude"].max() + MARGE_DEG

    log.info(f"  Emprise : [{lon_min:.4f}, {lat_min:.4f}] > [{lon_max:.4f}, {lat_max:.4f}]")

    sr_wgs84 = arcpy.SpatialReference(4326)
    array = arcpy.Array([
        arcpy.Point(lon_min, lat_min), arcpy.Point(lon_max, lat_min),
        arcpy.Point(lon_max, lat_max), arcpy.Point(lon_min, lat_max),
        arcpy.Point(lon_min, lat_min),
    ])
    polygon = arcpy.Polygon(array, sr_wgs84)

    if arcpy.Exists(emprise_wgs84):
        arcpy.management.Delete(emprise_wgs84)
    arcpy.management.CreateFeatureclass(GDB, "emprise_zone_wgs84", "POLYGON",
                                         spatial_reference=sr_wgs84)
    with arcpy.da.InsertCursor(emprise_wgs84, ["SHAPE@"]) as cur:
        cur.insertRow([polygon])

    arcpy.management.Project(emprise_wgs84, emprise_l93,
                              arcpy.SpatialReference(EPSG_LAMBERT))
    mark_done(cp, "emprise")
else:
    log.info("ETAPE 0 -- Emprise : deja fait, on passe")
    df_stations = pd.read_csv(STATIONS_CSV)
    df_stations["latitude"]  = pd.to_numeric(df_stations["latitude"],  errors="coerce")
    df_stations["longitude"] = pd.to_numeric(df_stations["longitude"], errors="coerce")
    df_stations = df_stations.dropna(subset=["latitude", "longitude"])

arcpy.env.extent = arcpy.Describe(emprise_wgs84).extent
arcpy.env.outputCoordinateSystem = arcpy.SpatialReference(EPSG_LAMBERT)


# =====================================================================
# ETAPE 1 : Import stations + buffers
# =====================================================================

stations_fc = os.path.join(GDB, "stations")
buffers_fc  = os.path.join(GDB, "stations_buffer_500m")

if not step_done(cp, "stations"):
    log.info("=" * 60)
    log.info("ETAPE 1 -- Import stations + buffers")
    log.info("=" * 60)

    stations_wgs84 = os.path.join(GDB, "stations_wgs84")
    sr_wgs84 = arcpy.SpatialReference(4326)

    arcpy.management.XYTableToPoint(STATIONS_CSV, stations_wgs84,
                                     x_field="longitude", y_field="latitude",
                                     coordinate_system=sr_wgs84)
    arcpy.management.Project(stations_wgs84, stations_fc,
                              arcpy.SpatialReference(EPSG_LAMBERT))
    n = int(arcpy.management.GetCount(stations_fc)[0])
    log.info(f"  {n} stations importees en Lambert-93")

    arcpy.analysis.Buffer(stations_fc, buffers_fc, BUFFER_DIST)
    log.info(f"  Buffers 500m crees")

    mark_done(cp, "stations")
else:
    log.info("ETAPE 1 -- Stations + buffers : deja fait, on passe")


# =====================================================================
# ETAPE 3 : LULC -- Occupation du sol
# =====================================================================

lulc_results = {}

if not step_done(cp, "lulc"):
    log.info("=" * 60)
    log.info("ETAPE 3 -- Occupation du sol (LULC)")
    log.info("  Si couche Time Series : verifiez que 2023 est affiche")
    log.info("=" * 60)

    lulc_src = trouver_raster(LULC_LOCAL, LULC_LAYER_NAME, "LULC")

    if lulc_src:
        lulc_clip = clipper_raster(lulc_src, "lulc_zone", "LULC")

        if lulc_clip:
            tab_area = os.path.join(GDB, "lulc_tabulate_area")
            try:
                arcpy.sa.TabulateArea(
                    in_zone_data=buffers_fc,
                    zone_field="code_station",
                    in_class_data=lulc_clip,
                    class_field="Value",
                    out_table=tab_area,
                    processing_cell_size=10
                )

                fields = [f.name for f in arcpy.ListFields(tab_area)]
                with arcpy.da.SearchCursor(tab_area, fields) as cur:
                    for row in cur:
                        d = dict(zip(fields, row))
                        code = str(d.get("code_station", d.get("OBJECTID", "")))
                        total = sum(d.get(f"VALUE_{v}", 0) or 0 for v in LULC_CLASSES)
                        if total > 0:
                            lulc_results[code] = {
                                f"pct_{nom}": round(((d.get(f"VALUE_{v}", 0) or 0) / total) * 100, 1)
                                for v, nom in LULC_CLASSES.items()
                            }

                log.info(f"  LULC calcule pour {len(lulc_results)} stations")
                # Sauver les resultats intermediaires
                cp["lulc_results"] = lulc_results
                mark_done(cp, "lulc")

            except Exception as e:
                log.error(f"  TabulateArea echoue : {e}")
                log.info("  Verifiez que la couche LULC est bien un raster avec valeurs entieres")
    else:
        log.warning("  LULC non disponible, etape sautee")
        mark_done(cp, "lulc")
else:
    log.info("ETAPE 3 -- LULC : deja fait, on passe")
    lulc_results = cp.get("lulc_results", {})


# =====================================================================
# ETAPE 4 : Pente moyenne
# =====================================================================

pente_results = {}

if not step_done(cp, "pente"):
    log.info("=" * 60)
    log.info("ETAPE 4 -- Pente moyenne")
    log.info("=" * 60)

    dem_src = trouver_raster(DEM_LOCAL, DEM_LAYER_NAME, "DEM")

    if dem_src:
        dem_clip = clipper_raster(dem_src, "dem_zone", "DEM")

        if dem_clip:
            try:
                slope_raster = os.path.join(GDB, "slope_degrees")
                out_slope = arcpy.sa.Slope(dem_clip, "DEGREE")
                out_slope.save(slope_raster)
                log.info("  Raster de pente calcule")

                zonal = os.path.join(GDB, "pente_zonal_stats")
                arcpy.sa.ZonalStatisticsAsTable(
                    buffers_fc, "code_station", slope_raster,
                    zonal, statistics_type="MEAN"
                )

                with arcpy.da.SearchCursor(zonal, ["code_station", "MEAN"]) as c:
                    for code, mean_slope in c:
                        pente_results[str(code)] = round(mean_slope, 2) if mean_slope else None

                log.info(f"  Pente calculee pour {len(pente_results)} stations")
                cp["pente_results"] = pente_results
                mark_done(cp, "pente")

            except Exception as e:
                log.error(f"  Calcul pente echoue : {e}")
    else:
        log.warning("  DEM non disponible, etape sautee")
        mark_done(cp, "pente")
else:
    log.info("ETAPE 4 -- Pente : deja fait, on passe")
    pente_results = cp.get("pente_results", {})


# =====================================================================
# ETAPE 5 : Geologie BRGM
# =====================================================================

geol_results = {}

if not step_done(cp, "geologie"):
    log.info("=" * 60)
    log.info("ETAPE 5 -- Geologie BRGM")
    log.info("=" * 60)

    if os.path.exists(GEOL_SHP) or arcpy.Exists(GEOL_SHP):
        geol_join = os.path.join(GDB, "stations_geologie")
        arcpy.analysis.SpatialJoin(stations_fc, GEOL_SHP, geol_join,
                                    join_type="KEEP_ALL", match_option="INTERSECT")

        geol_fields = [f.name for f in arcpy.ListFields(geol_join)]
        log.info(f"  Champs : {geol_fields}")

        geol_col = None
        for c in ["NOTATION", "DESCR", "LITHOLOGIE", "CODE_LEG", "NOM_FORM",
                   "LEGEND", "Description", "notation", "descr", "lithologie"]:
            if c in geol_fields:
                geol_col = c; break

        if geol_col:
            with arcpy.da.SearchCursor(geol_join, ["code_station", geol_col]) as cur:
                for code, geol in cur:
                    geol_results[str(code)] = str(geol) if geol else "Inconnu"
            log.info(f"  Geologie pour {len(geol_results)} stations (champ: {geol_col})")
        else:
            log.warning(f"  Aucun champ geologique reconnu dans : {geol_fields}")
    else:
        log.info("  Pas de shapefile local, tentative WFS BRGM...")
        try:
            import requests as req

            lat_min = df_stations["latitude"].min() - MARGE_DEG
            lat_max = df_stations["latitude"].max() + MARGE_DEG
            lon_min = df_stations["longitude"].min() - MARGE_DEG
            lon_max = df_stations["longitude"].max() + MARGE_DEG

            wfs_url = (
                "https://geoservices.brgm.fr/geologie?"
                "SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
                "&TYPENAMES=ms:GeoUnit_50000"
                "&SRSNAME=EPSG:4326"
                f"&BBOX={lat_min},{lon_min},{lat_max},{lon_max},EPSG:4326"
                "&OUTPUTFORMAT=application/json"
                "&COUNT=5000"
            )

            r = req.get(wfs_url, timeout=120)
            if r.status_code == 200:
                geojson = r.json()
                features = geojson.get("features", [])
                log.info(f"  WFS BRGM : {len(features)} entites")

                if features:
                    geol_file = os.path.join(SIG_DIR, "geologie_brgm_wfs.geojson")
                    with open(geol_file, "w", encoding="utf-8") as f:
                        json.dump(geojson, f)

                    geol_fc = os.path.join(GDB, "geologie_brgm")
                    arcpy.conversion.JSONToFeatures(geol_file, geol_fc)

                    geol_join = os.path.join(GDB, "stations_geologie_wfs")
                    arcpy.analysis.SpatialJoin(stations_fc, geol_fc, geol_join,
                                                join_type="KEEP_ALL", match_option="INTERSECT")

                    geol_fields = [f.name for f in arcpy.ListFields(geol_join)]
                    for c in ["notation", "NOTATION", "descr", "DESCR", "lithologie", "description"]:
                        if c in geol_fields:
                            with arcpy.da.SearchCursor(geol_join, ["code_station", c]) as cur:
                                for code, geol in cur:
                                    geol_results[str(code)] = str(geol) if geol else "Inconnu"
                            log.info(f"  Geologie WFS pour {len(geol_results)} stations")
                            break
            else:
                log.warning(f"  WFS BRGM : statut {r.status_code}")
        except Exception as e:
            log.warning(f"  WFS BRGM echoue : {e}")

    cp["geol_results"] = geol_results
    mark_done(cp, "geologie")
else:
    log.info("ETAPE 5 -- Geologie : deja fait, on passe")
    geol_results = cp.get("geol_results", {})


# =====================================================================
# ETAPE 6 : Export CSV
# =====================================================================

log.info("=" * 60)
log.info("ETAPE 6 -- Export stations_context.csv")
log.info("=" * 60)

df_context = df_stations[["code_station"]].copy()
df_context["code_station"] = df_context["code_station"].astype(str).str.strip().str.lstrip("0")
df_context["code_station"] = df_context["code_station"].replace("", "0")

if lulc_results:
    df_lulc = pd.DataFrame.from_dict(lulc_results, orient="index").reset_index()
    df_lulc = df_lulc.rename(columns={"index": "code_station"})
    df_context = df_context.merge(df_lulc, on="code_station", how="left")
    log.info(f"  + LULC : {len(df_lulc.columns)-1} colonnes")

if pente_results:
    df_pente = pd.DataFrame([
        {"code_station": k, "pente_moy_deg": v} for k, v in pente_results.items()
    ])
    df_context = df_context.merge(df_pente, on="code_station", how="left")
    log.info(f"  + Pente moyenne")

if geol_results:
    df_geol = pd.DataFrame([
        {"code_station": k, "geologie": v} for k, v in geol_results.items()
    ])
    df_context = df_context.merge(df_geol, on="code_station", how="left")
    log.info(f"  + Geologie")

df_context.to_csv(SORTIE, index=False, encoding="utf-8-sig")

n_lulc  = df_context.filter(like="pct_").notna().any(axis=1).sum() if lulc_results else 0
n_pente = df_context["pente_moy_deg"].notna().sum() if "pente_moy_deg" in df_context.columns else 0
n_geol  = df_context["geologie"].notna().sum() if "geologie" in df_context.columns else 0

log.info(f"")
log.info(f"  stations_context.csv exporte : {SORTIE}")
log.info(f"  Stations : {len(df_context)}")
log.info(f"  LULC     : {n_lulc}/{len(df_context)}")
log.info(f"  Pente    : {n_pente}/{len(df_context)}")
log.info(f"  Geologie : {n_geol}/{len(df_context)}")

# Nettoyer le checkpoint (tout est termine)
if os.path.exists(CHECKPOINT):
    os.remove(CHECKPOINT)
    log.info("  Checkpoint supprime (tout est termine)")

arcpy.CheckInExtension("Spatial")
log.info("")
log.info("  Prochaine etape : python 04c_integrer_sig_master.py")
