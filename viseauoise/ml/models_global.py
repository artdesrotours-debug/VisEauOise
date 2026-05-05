"""
VisEauOise ML — Modeles globaux (LightGBM, XGBoost, RandomForest).
Entraines sur toutes les stations avec features tabulaires.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from .config import HORIZON_COURT, HORIZON_LONG, log
from .features import encode_features, select_backtest_cutoffs
from .quality import est_depassement, score_qualite

try:
    import lightgbm as lgb
    USE_LGB = True
except ImportError:
    USE_LGB = False
    log.warning("lightgbm non installe — LightGBM desactive")

try:
    import xgboost as xgb
    USE_XGB = True
except ImportError:
    USE_XGB = False
    log.warning("xgboost non installe — XGBoost desactive")


def make_lgb_reg():
    if not USE_LGB:
        return None
    return lgb.LGBMRegressor(
        learning_rate=0.03, n_estimators=300, num_leaves=31,
        min_child_samples=10, subsample=0.9, colsample_bytree=0.9,
        random_state=42, verbose=-1,
    )


def make_lgb_clf():
    if not USE_LGB:
        return None
    return lgb.LGBMClassifier(
        learning_rate=0.03, n_estimators=250, num_leaves=31,
        min_child_samples=10, subsample=0.9, colsample_bytree=0.9,
        random_state=42, verbose=-1,
    )


def make_xgb_reg():
    if not USE_XGB:
        return None
    return xgb.XGBRegressor(
        learning_rate=0.03, n_estimators=300, max_depth=6,
        min_child_weight=5, subsample=0.9, colsample_bytree=0.9,
        random_state=42, verbosity=0, tree_method="hist",
    )


def make_xgb_clf():
    if not USE_XGB:
        return None
    return xgb.XGBClassifier(
        learning_rate=0.03, n_estimators=250, max_depth=6,
        min_child_weight=5, subsample=0.9, colsample_bytree=0.9,
        random_state=42, verbosity=0, tree_method="hist",
        eval_metric="logloss",
    )


def make_rf_reg():
    return RandomForestRegressor(
        n_estimators=300, max_depth=10, min_samples_leaf=3,
        random_state=42, n_jobs=-1,
    )


def make_rf_clf():
    return RandomForestClassifier(
        n_estimators=300, max_depth=10, min_samples_leaf=3,
        class_weight="balanced", random_state=42, n_jobs=-1,
    )


GLOBAL_MODELS = {}
if USE_LGB:
    GLOBAL_MODELS["LightGBM"] = {"reg": make_lgb_reg, "clf": make_lgb_clf}
if USE_XGB:
    GLOBAL_MODELS["XGBoost"] = {"reg": make_xgb_reg, "clf": make_xgb_clf}
GLOBAL_MODELS["RandomForest"] = {"reg": make_rf_reg, "clf": make_rf_clf}


def predict_proba_safe(model, X):
    if model is None or not hasattr(model, "predict_proba"):
        return np.array([np.nan] * len(X))
    proba = model.predict_proba(X)
    if proba.ndim == 2 and proba.shape[1] >= 2:
        return proba[:, 1]
    return np.array([np.nan] * len(X))


def train_single_global_model(model_name, reg_factory, clf_factory, panel, feature_cols, param):
    """Entraine un modele global (reg + clf) pour tous les horizons."""
    bundle = {"model_name": model_name, "horizons": {}, "eval_reg": [], "eval_clf": []}

    for horizon in range(1, HORIZON_LONG + 1):
        dataset = panel.copy()
        dataset["target"] = dataset.groupby("code_station")["resultat_obs"].shift(-horizon)
        dataset["forecast_date"] = dataset["date_mois"] + pd.offsets.MonthEnd(horizon)
        dataset = dataset[(dataset["is_observed"] == 1) & dataset["target"].notna()].copy()
        if len(dataset) < 20:
            continue

        dataset["target_exceedance"] = dataset["target"].apply(lambda x: int(est_depassement(param, x)))
        cutoffs = select_backtest_cutoffs(dataset)
        eval_reg_rows = []
        eval_clf_rows = []
        station_cols_for_h = None

        for cutoff in cutoffs:
            train = dataset[dataset["forecast_date"] <= cutoff].copy()
            valid = dataset[dataset["date_mois"] == cutoff].copy()
            if len(train) < 20 or len(valid) == 0:
                continue

            X_train, station_cols_for_h = encode_features(train, feature_cols, station_cols_for_h)
            y_train = train["target"].astype(float)

            reg = reg_factory()
            if reg is None:
                continue
            reg.fit(X_train, y_train)

            X_valid, _ = encode_features(valid, feature_cols, station_cols_for_h)
            preds = reg.predict(X_valid)

            for _, row_valid, pred in zip(range(len(valid)), valid.itertuples(index=False), preds):
                eval_reg_rows.append({
                    "code_station": row_valid.code_station,
                    "horizon": horizon,
                    "cutoff": pd.Timestamp(cutoff),
                    "actual": float(row_valid.target),
                    "pred": float(pred),
                    "abs_err": abs(float(row_valid.target) - float(pred)),
                })

            if train["target_exceedance"].nunique() >= 2:
                clf = clf_factory()
                if clf is not None:
                    clf.fit(X_train, train["target_exceedance"].astype(int))
                    probas = predict_proba_safe(clf, X_valid)
                    for _, row_valid, proba in zip(range(len(valid)), valid.itertuples(index=False), probas):
                        eval_clf_rows.append({
                            "code_station": row_valid.code_station,
                            "horizon": horizon,
                            "cutoff": pd.Timestamp(cutoff),
                            "actual": int(row_valid.target_exceedance),
                            "proba": float(proba) if not np.isnan(proba) else np.nan,
                        })

        X_full, station_cols_full = encode_features(dataset, feature_cols, None)
        reg_final = reg_factory()
        if reg_final is None:
            continue
        reg_final.fit(X_full, dataset["target"].astype(float))

        clf_final = None
        if dataset["target_exceedance"].nunique() >= 2:
            clf_final = clf_factory()
            if clf_final is not None:
                clf_final.fit(X_full, dataset["target_exceedance"].astype(int))

        eval_reg_df = pd.DataFrame(eval_reg_rows)
        eval_clf_df = pd.DataFrame(eval_clf_rows)
        mae = float(eval_reg_df["abs_err"].mean()) if not eval_reg_df.empty else None
        q_low = q_high = None
        if not eval_reg_df.empty:
            residuals = eval_reg_df["actual"] - eval_reg_df["pred"]
            q_low = float(np.quantile(residuals, 0.1))
            q_high = float(np.quantile(residuals, 0.9))

        bundle["horizons"][horizon] = {
            "reg_model": reg_final,
            "clf_model": clf_final,
            "feature_cols": feature_cols,
            "station_cols": station_cols_full,
            "mae": mae,
            "resid_q10": q_low,
            "resid_q90": q_high,
        }
        if not eval_reg_df.empty:
            bundle["eval_reg"].append(eval_reg_df)
        if not eval_clf_df.empty:
            bundle["eval_clf"].append(eval_clf_df)

    bundle["eval_reg"] = pd.concat(bundle["eval_reg"], ignore_index=True) if bundle["eval_reg"] else pd.DataFrame()
    bundle["eval_clf"] = pd.concat(bundle["eval_clf"], ignore_index=True) if bundle["eval_clf"] else pd.DataFrame()
    return bundle


def train_all_global_models(panel, feature_cols, param):
    """Entraine tous les modeles globaux disponibles et retourne un dict de bundles."""
    bundles = {}
    for model_name, factories in GLOBAL_MODELS.items():
        log.debug(f"    Entrainement global {model_name}...")
        bundle = train_single_global_model(
            model_name, factories["reg"], factories["clf"],
            panel, feature_cols, param,
        )
        if bundle["horizons"]:
            bundles[model_name] = bundle
    return bundles


def predict_global(bundle, latest_row, param):
    preds = []
    latest_df = pd.DataFrame([latest_row])
    for horizon in range(1, HORIZON_LONG + 1):
        info = bundle["horizons"].get(horizon)
        if not info:
            continue
        X_row, _ = encode_features(latest_df, info["feature_cols"], info["station_cols"])
        pred = max(0.0, float(info["reg_model"].predict(X_row)[0]))
        proba = predict_proba_safe(info["clf_model"], X_row)[0]
        entry = {
            "date": (pd.Timestamp(latest_row["date_mois"]) + pd.offsets.MonthEnd(horizon)).strftime("%Y-%m-%d"),
            "valeur": round(pred, 3),
            "horizon": "court" if horizon <= HORIZON_COURT else "long",
            "qualite": score_qualite(param, pred),
            "risque_depassement": round(float(proba), 3) if not np.isnan(proba) else None,
            "depassement_prevu": bool(proba >= 0.5) if not np.isnan(proba) else est_depassement(param, pred),
        }
        if info["resid_q10"] is not None and info["resid_q90"] is not None:
            entry["bas"] = round(max(0.0, pred + info["resid_q10"]), 3)
            entry["haut"] = round(max(0.0, pred + info["resid_q90"]), 3)
        preds.append(entry)
    return preds
