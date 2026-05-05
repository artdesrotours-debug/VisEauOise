"""
VisEauOise ML — Construction des features mensuelles et du panel.
"""

import numpy as np
import pandas as pd

from .config import BACKTEST_FOLDS


def add_monthly_target_fill(frame):
    frame = frame.copy()
    frame["resultat_model"] = frame["resultat_obs"]
    frame["resultat_model"] = frame["resultat_model"].interpolate(limit=2, limit_direction="both")
    climatologie = frame.groupby(frame["date_mois"].dt.month)["resultat_obs"].transform("mean")
    frame["resultat_model"] = frame["resultat_model"].fillna(climatologie)
    frame["resultat_model"] = frame["resultat_model"].fillna(frame["resultat_obs"].median())
    return frame


def fill_monthly_exogenous(frame, meteo_cols):
    frame = frame.copy()
    for col in meteo_cols:
        if col not in frame.columns:
            continue
        climatologie = frame.groupby(frame["date_mois"].dt.month)[col].transform("mean")
        frame[col] = frame[col].fillna(climatologie)
        if frame[col].notna().any():
            frame[col] = frame[col].fillna(frame[col].median())
    return frame


def add_months_since_obs(series_obs):
    compteur = 0
    out = []
    for valeur in series_obs.tolist():
        out.append(compteur)
        if pd.notna(valeur):
            compteur = 0
        else:
            compteur += 1
    return pd.Series(out, index=series_obs.index)


def encode_features(df_input, feature_cols, station_columns=None):
    X = df_input[feature_cols].copy().apply(pd.to_numeric, errors="coerce").fillna(0.0)
    station_dummies = pd.get_dummies(df_input["code_station"], prefix="st", dtype=float)
    if station_columns is None:
        station_columns = station_dummies.columns.tolist()
    station_dummies = station_dummies.reindex(columns=station_columns, fill_value=0.0)
    X = pd.concat([X.reset_index(drop=True), station_dummies.reset_index(drop=True)], axis=1)
    return X, station_columns


def select_backtest_cutoffs(dataset):
    cutoffs = []
    for cutoff in sorted(dataset["date_mois"].dropna().unique()):
        train = dataset[dataset["forecast_date"] <= cutoff]
        valid = dataset[dataset["date_mois"] == cutoff]
        if len(train) >= 30 and len(valid) >= 3:
            cutoffs.append(pd.Timestamp(cutoff))
    if len(cutoffs) > BACKTEST_FOLDS:
        cutoffs = cutoffs[-BACKTEST_FOLDS:]
    return cutoffs


def build_monthly_panel(df_param, monthly_meteo, station_static, param):
    panel_parts = []
    meteo_cols = [c for c in monthly_meteo.columns if c not in ["code_station", "date_mois"]]
    for code, grp in df_param.groupby("code_station"):
        grp = grp.sort_values("date_prelevement").copy()
        grp["date_mois"] = grp["date_prelevement"].dt.to_period("M").dt.to_timestamp("M")
        monthly_obs = grp.groupby("date_mois")["resultat"].median()
        if monthly_obs.empty:
            continue
        full_idx = pd.date_range(monthly_obs.index.min(), monthly_obs.index.max(), freq="M")
        st = pd.DataFrame(index=full_idx)
        st.index.name = "date_mois"
        st["resultat_obs"] = monthly_obs.reindex(full_idx)
        st["n_obs_mois"] = grp.groupby("date_mois").size().reindex(full_idx).fillna(0).astype(int)
        st["is_observed"] = st["resultat_obs"].notna().astype(int)
        st["code_station"] = code
        st = st.reset_index()
        st = st.merge(monthly_meteo, on=["code_station", "date_mois"], how="left")
        st = st.merge(station_static, on="code_station", how="left")
        st = add_monthly_target_fill(st)
        st = fill_monthly_exogenous(st, meteo_cols)

        st["mois"] = st["date_mois"].dt.month
        st["annee"] = st["date_mois"].dt.year
        st["trimestre"] = st["date_mois"].dt.quarter
        st["sin_mois"] = np.sin(2 * np.pi * st["mois"] / 12)
        st["cos_mois"] = np.cos(2 * np.pi * st["mois"] / 12)
        st["trend"] = np.arange(len(st))
        st["months_since_obs"] = add_months_since_obs(st["resultat_obs"])
        st["current_level"] = st["resultat_model"]

        for lag in [1, 2, 3, 6, 12]:
            st[f"lag{lag}"] = st["resultat_model"].shift(lag)
        st["roll3"] = st["resultat_model"].rolling(3, min_periods=1).mean()
        st["roll6"] = st["resultat_model"].rolling(6, min_periods=1).mean()
        st["roll12"] = st["resultat_model"].rolling(12, min_periods=1).mean()
        st["std3"] = st["resultat_model"].rolling(3, min_periods=1).std().fillna(0.0)
        st["std6"] = st["resultat_model"].rolling(6, min_periods=1).std().fillna(0.0)
        st["delta_1m"] = st["resultat_model"] - st["lag1"]
        st["seasonal_gap"] = st["resultat_model"] - st["lag12"]
        st["param"] = param
        panel_parts.append(st)

    if not panel_parts:
        return pd.DataFrame(), []

    panel = pd.concat(panel_parts, ignore_index=True).sort_values(["code_station", "date_mois"]).reset_index(drop=True)
    feature_cols = [
        "mois", "annee", "trimestre", "sin_mois", "cos_mois", "trend",
        "months_since_obs", "current_level",
        "lag1", "lag2", "lag3", "lag6", "lag12",
        "roll3", "roll6", "roll12", "std3", "std6",
        "delta_1m", "seasonal_gap", "n_obs_mois",
    ]
    for col in meteo_cols:
        if col in panel.columns:
            feature_cols.append(col)
    static_cols = [c for c in station_static.columns
                   if c not in ["code_station", "libelle_station", "latitude", "longitude",
                                "libelle_commune", "nom_cours_eau"]]
    for col in static_cols:
        if col in panel.columns:
            feature_cols.append(col)
    feature_cols = [c for c in feature_cols if c in panel.columns]
    return panel, feature_cols
