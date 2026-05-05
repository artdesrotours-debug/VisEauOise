"""
VisEauOise ML — Chargement et agregation des donnees.
"""

import numpy as np
import pandas as pd

from .config import METEO_RAW
from .quality import clean_code


def aggregate_monthly_meteo():
    if not METEO_RAW.exists():
        return pd.DataFrame(columns=["code_station", "date_mois"])
    meteo = pd.read_csv(METEO_RAW, low_memory=False)
    meteo["code_station"] = meteo["code_station"].apply(clean_code)
    meteo["date"] = pd.to_datetime(meteo["date"], errors="coerce")
    meteo = meteo.dropna(subset=["date"])
    for col in ["precipitation_mm", "temp_max_c", "temp_min_c", "temp_moy_c",
                 "amplitude_thermique_c", "pluie_cumul_7j", "pluie_cumul_30j",
                 "temp_moy_30j", "pluie_temp_ratio_30j", "jours_secs_consecutifs"]:
        if col in meteo.columns:
            meteo[col] = pd.to_numeric(meteo[col], errors="coerce")
    if "amplitude_thermique_c" not in meteo.columns:
        meteo["amplitude_thermique_c"] = meteo["temp_max_c"] - meteo["temp_min_c"]
    meteo["jour_pluvieux"] = (meteo["precipitation_mm"].fillna(0) >= 1.0).astype(int)
    meteo["date_mois"] = meteo["date"].dt.to_period("M").dt.to_timestamp("M")

    agg_dict = {
        "precipitation_mm": "sum",
        "jour_pluvieux": "sum",
        "temp_moy_c": "mean",
        "temp_max_c": "max",
        "temp_min_c": "min",
        "amplitude_thermique_c": "mean",
    }
    for col, agg in [("pluie_cumul_7j", "max"), ("pluie_cumul_30j", "max"),
                      ("temp_moy_30j", "last"), ("pluie_temp_ratio_30j", "last"),
                      ("jours_secs_consecutifs", "last")]:
        if col in meteo.columns:
            agg_dict[col] = agg

    monthly = meteo.groupby(["code_station", "date_mois"], as_index=False).agg(agg_dict).rename(columns={
        "precipitation_mm": "precip_sum_mois_mm",
        "jour_pluvieux": "pluie_jours_mois",
        "temp_moy_c": "temp_moy_mois_c",
        "temp_max_c": "temp_max_mois_c",
        "temp_min_c": "temp_min_mois_c",
        "amplitude_thermique_c": "amplitude_moy_mois_c",
        "pluie_cumul_7j": "pluie_cumul_7j_max",
        "pluie_cumul_30j": "pluie_cumul_30j_fin",
        "temp_moy_30j": "temp_moy_30j_fin",
        "pluie_temp_ratio_30j": "pluie_temp_ratio_30j_fin",
        "jours_secs_consecutifs": "jours_secs_consecutifs_fin",
    })
    monthly = monthly.sort_values(["code_station", "date_mois"]).reset_index(drop=True)

    monthly["precip_3m_sum_mm"] = monthly.groupby("code_station")["precip_sum_mois_mm"].transform(lambda s: s.rolling(3, min_periods=1).sum())
    monthly["precip_6m_sum_mm"] = monthly.groupby("code_station")["precip_sum_mois_mm"].transform(lambda s: s.rolling(6, min_periods=1).sum())
    monthly["pluie_jours_3m"] = monthly.groupby("code_station")["pluie_jours_mois"].transform(lambda s: s.rolling(3, min_periods=1).sum())
    monthly["temp_3m_mean_c"] = monthly.groupby("code_station")["temp_moy_mois_c"].transform(lambda s: s.rolling(3, min_periods=1).mean())
    monthly["temp_6m_mean_c"] = monthly.groupby("code_station")["temp_moy_mois_c"].transform(lambda s: s.rolling(6, min_periods=1).mean())
    climatologie = monthly.groupby(["code_station", monthly["date_mois"].dt.month])["precip_sum_mois_mm"].transform("mean")
    monthly["precip_anomalie_pct"] = np.where(
        climatologie.notna() & (climatologie.abs() > 1e-9),
        (monthly["precip_sum_mois_mm"] / climatologie) - 1.0, 0.0,
    )
    return monthly
