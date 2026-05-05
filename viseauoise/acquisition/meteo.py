"""
VisEauOise - acquisition.meteo
Telecharge les donnees meteorologiques depuis Open-Meteo et calcule
les features hydro-meteorologiques (cumuls, rolling, jours secs, etc.).
"""

import json
import time

import numpy as np
import pandas as pd
import requests

from viseauoise.config import load_config, resolve_path, setup_logging

# --- Configuration ---
CFG = load_config()
PATHS = CFG["paths"]
METEO_CFG = CFG["meteo"]

ANALYSES_SLIM = resolve_path(PATHS["analyses_slim"])
SORTIE = resolve_path(PATHS["meteo_stations"])
PROGRESSION = resolve_path(PATHS["meteo_progression"])
CACHE_ZONES = resolve_path(PATHS["meteo_zones_cache"])
CACHE_META = resolve_path(PATHS["meteo_cache_meta"])

ZONE_DECIMALS = METEO_CFG["zone_decimals"]
PRE_ROLLING_DAYS = METEO_CFG["pre_rolling_days"]
REQUEST_SLEEP_S = METEO_CFG["request_sleep_s"]
MAX_RETRIES = METEO_CFG["max_retries"]
API_URL = CFG["api"]["open_meteo"]

log = setup_logging(CFG, name="meteo")


def reset_fichiers(reason):
    log.warning(f"[reset] {reason}")
    for chemin in [SORTIE, PROGRESSION, CACHE_ZONES, CACHE_META]:
        if chemin.exists():
            chemin.unlink()
            log.info(f"  Supprime : {chemin}")


def charger_stations():
    usecols = ["code_station", "libelle_station", "latitude", "longitude", "date_prelevement"]
    coords = pd.read_csv(ANALYSES_SLIM, low_memory=False, usecols=usecols)
    coords["code_station"] = coords["code_station"].astype(str).str.strip().str.lstrip("0")
    coords["code_station"] = coords["code_station"].replace("", "0")
    coords["latitude"] = pd.to_numeric(coords["latitude"], errors="coerce")
    coords["longitude"] = pd.to_numeric(coords["longitude"], errors="coerce")
    coords["date_prelevement"] = pd.to_datetime(coords["date_prelevement"], errors="coerce")
    coords = coords.dropna(subset=["latitude", "longitude", "date_prelevement"])
    return coords


def determiner_plage_temporelle(coords):
    date_min = coords["date_prelevement"].min().normalize()
    date_max = coords["date_prelevement"].max().normalize()
    date_debut = (date_min - pd.Timedelta(days=PRE_ROLLING_DAYS)).strftime("%Y-%m-%d")
    date_fin = date_max.strftime("%Y-%m-%d")
    return date_debut, date_fin


def ecrire_meta(date_debut, date_fin):
    meta = {"date_debut": date_debut, "date_fin": date_fin, "zone_decimals": ZONE_DECIMALS}
    with open(CACHE_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def cache_compatible(date_debut, date_fin):
    if not CACHE_ZONES.exists() or not CACHE_META.exists():
        return False
    try:
        with open(CACHE_META, "r", encoding="utf-8") as f:
            meta = json.load(f)
    except Exception as e:
        log.warning(f"Lecture meta cache impossible : {e}")
        return False
    if meta.get("zone_decimals") != ZONE_DECIMALS:
        return False
    if meta.get("date_debut") != date_debut or meta.get("date_fin") != date_fin:
        return False
    try:
        cache = pd.read_csv(CACHE_ZONES, usecols=["date"], low_memory=False)
        dates = pd.to_datetime(cache["date"], errors="coerce").dropna()
        if dates.empty:
            return False
        return str(dates.min().date()) <= date_debut and str(dates.max().date()) >= date_fin
    except Exception as e:
        log.warning(f"Verification du cache impossible : {e}")
        return False


def charger_progression():
    if not PROGRESSION.exists():
        return set()
    try:
        prog = pd.read_csv(PROGRESSION)
        if {"lat_r", "lon_r"}.issubset(prog.columns):
            return set(zip(prog["lat_r"].astype(str), prog["lon_r"].astype(str)))
    except Exception as e:
        log.warning(f"Lecture progression impossible : {e}")
    return set()


def append_cache(df_zone):
    mode = "a" if CACHE_ZONES.exists() else "w"
    header = not CACHE_ZONES.exists()
    df_zone.to_csv(CACHE_ZONES, mode=mode, header=header, index=False, encoding="utf-8-sig")


def append_progression(lat, lon):
    row = pd.DataFrame([{"lat_r": lat, "lon_r": lon}])
    mode = "a" if PROGRESSION.exists() else "w"
    header = not PROGRESSION.exists()
    row.to_csv(PROGRESSION, mode=mode, header=header, index=False)


def telecharger_zone(lat, lon, date_debut, date_fin):
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": date_debut, "end_date": date_fin,
        "daily": ",".join(["precipitation_sum", "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean"]),
        "timezone": "Europe/Paris",
    }
    for tentative in range(MAX_RETRIES):
        try:
            response = requests.get(API_URL, params=params, timeout=60)
            if response.status_code == 200:
                daily = response.json().get("daily", {})
                dates = daily.get("time", [])
                if not dates:
                    return None, "reponse vide"
                df_zone = pd.DataFrame({
                    "lat_r": lat, "lon_r": lon, "date": dates,
                    "precipitation_mm": daily.get("precipitation_sum", [None] * len(dates)),
                    "temp_max_c": daily.get("temperature_2m_max", [None] * len(dates)),
                    "temp_min_c": daily.get("temperature_2m_min", [None] * len(dates)),
                    "temp_moy_c": daily.get("temperature_2m_mean", [None] * len(dates)),
                })
                return df_zone, None
            if response.status_code == 429:
                pause_s = 45 * (tentative + 1)
                log.info(f"  Pause rate limit {pause_s}s ({tentative + 1}/{MAX_RETRIES})...")
                time.sleep(pause_s)
                continue
            return None, f"statut {response.status_code}"
        except Exception as e:
            if tentative + 1 == MAX_RETRIES:
                return None, str(e)
            time.sleep(5)
    return None, "echec inconnu"


def ajouter_features_hydro(df_station):
    df_station = df_station.sort_values(["code_station", "date"]).copy()
    for col in ["precipitation_mm", "temp_max_c", "temp_min_c", "temp_moy_c"]:
        df_station[col] = pd.to_numeric(df_station[col], errors="coerce")

    df_station["amplitude_thermique_c"] = df_station["temp_max_c"] - df_station["temp_min_c"]
    df_station["jour_pluvieux"] = (df_station["precipitation_mm"].fillna(0) >= 1.0).astype(int)

    for fenetre in [3, 7, 14, 30]:
        df_station[f"pluie_cumul_{fenetre}j"] = (
            df_station.groupby("code_station")["precipitation_mm"]
            .transform(lambda s: s.rolling(fenetre, min_periods=1).sum())
        )
    for fenetre in [7, 30]:
        df_station[f"pluie_jours_{fenetre}j"] = (
            df_station.groupby("code_station")["jour_pluvieux"]
            .transform(lambda s: s.rolling(fenetre, min_periods=1).sum())
        )

    df_station["pluie_intensite_7j"] = np.where(
        df_station["pluie_jours_7j"] > 0,
        df_station["pluie_cumul_7j"] / df_station["pluie_jours_7j"], 0.0,
    )
    df_station["temp_moy_7j"] = df_station.groupby("code_station")["temp_moy_c"].transform(lambda s: s.rolling(7, min_periods=1).mean())
    df_station["temp_moy_30j"] = df_station.groupby("code_station")["temp_moy_c"].transform(lambda s: s.rolling(30, min_periods=1).mean())
    df_station["amplitude_thermique_7j"] = df_station.groupby("code_station")["amplitude_thermique_c"].transform(lambda s: s.rolling(7, min_periods=1).mean())
    df_station["pluie_temp_ratio_30j"] = df_station["pluie_cumul_30j"] / (df_station["temp_moy_30j"].abs() + 1.0)

    def _jours_secs(series):
        compteur = 0
        out = []
        for valeur in series.fillna(0).tolist():
            if valeur < 1.0:
                compteur += 1
            else:
                compteur = 0
            out.append(compteur)
        return pd.Series(out, index=series.index)

    df_station["jours_secs_consecutifs"] = df_station.groupby("code_station")["precipitation_mm"].transform(_jours_secs)
    return df_station.drop(columns=["jour_pluvieux"])


def main():
    log.info("=== Recuperation meteo ===")

    coords = charger_stations()
    date_debut, date_fin = determiner_plage_temporelle(coords)

    if PROGRESSION.exists() and not CACHE_ZONES.exists():
        reset_fichiers("Progression presente sans cache meteo associe.")
    elif CACHE_ZONES.exists() and not cache_compatible(date_debut, date_fin):
        reset_fichiers("Le cache meteo ne correspond plus a la plage demandee.")

    coords = coords.drop_duplicates("code_station").reset_index(drop=True)
    log.info(f"{len(coords)} stations trouvees.")
    log.info(f"Plage meteo cible : {date_debut} -> {date_fin}")

    coords["lat_r"] = coords["latitude"].round(ZONE_DECIMALS)
    coords["lon_r"] = coords["longitude"].round(ZONE_DECIMALS)
    zones = coords[["lat_r", "lon_r"]].drop_duplicates().reset_index(drop=True)
    log.info(f"{len(zones)} zones geographiques uniques a telecharger.")

    deja_faits = charger_progression()
    if deja_faits:
        log.info(f"Reprise detectee : {len(deja_faits)} zones deja telechargees.")

    ecrire_meta(date_debut, date_fin)
    erreurs = []

    for _, zone in zones.iterrows():
        lat, lon = zone["lat_r"], zone["lon_r"]
        cle = (str(lat), str(lon))
        if cle in deja_faits:
            continue
        df_zone, erreur = telecharger_zone(lat, lon, date_debut, date_fin)
        if df_zone is not None:
            append_cache(df_zone)
            append_progression(lat, lon)
            log.info(f"  OK ({lat},{lon}) - {len(df_zone)} jours")
        else:
            log.warning(f"  KO ({lat},{lon}) - {erreur}")
            erreurs.append((lat, lon, erreur))
        time.sleep(REQUEST_SLEEP_S)

    if not CACHE_ZONES.exists():
        log.warning("Aucune donnee telechargee.")
        return

    log.info("Assemblage du cache meteo...")
    df_meteo = pd.read_csv(CACHE_ZONES, low_memory=False)
    df_meteo["date"] = pd.to_datetime(df_meteo["date"], errors="coerce")
    df_meteo = df_meteo.dropna(subset=["date"])
    df_meteo = df_meteo.drop_duplicates(subset=["lat_r", "lon_r", "date"])

    coords_final = coords.merge(df_meteo, on=["lat_r", "lon_r"], how="left")
    coords_final = coords_final.drop(columns=["lat_r", "lon_r", "date_prelevement"])
    coords_final = coords_final.drop_duplicates(subset=["code_station", "date"])
    coords_final = ajouter_features_hydro(coords_final)
    coords_final = coords_final.sort_values(["code_station", "date"])
    coords_final.to_csv(SORTIE, index=False, encoding="utf-8-sig")

    log.info("Meteo terminee !")
    log.info(f"   Stations couvertes : {coords_final['code_station'].nunique()}")
    log.info(f"   Lignes totales     : {len(coords_final)}")
    log.info(f"   Periode            : {coords_final['date'].min().date()} -> {coords_final['date'].max().date()}")
    if erreurs:
        log.warning(f"   Zones en erreur    : {erreurs}")


if __name__ == "__main__":
    main()
