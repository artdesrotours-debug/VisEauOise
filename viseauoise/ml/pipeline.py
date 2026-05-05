"""
VisEauOise ML — Pipeline principal.
Orchestre chargement, features, entrainements, selection et sauvegarde.
"""

import numpy as np
import pandas as pd

from .config import (
    GLOBAL_MARGIN, HORIZON_LONG, MASTER, MIN_POINTS_LOCAL, MIN_POINTS_SERIE,
    PARAMS_CIBLES, SORTIE, VERSION, log
)
from .data_loader import aggregate_monthly_meteo
from .features import build_monthly_panel
from .models_global import GLOBAL_MODELS, predict_global, train_all_global_models
from .models_local import (
    USE_PROPHET, USE_SARIMA,
    backtest_local_model, forecast_prophet_monthly, forecast_sarima_monthly,
)
from .output import build_payload, save_predictions
from .quality import clean_code, confiance_from_mae, score_qualite


def main():
    log.info("=" * 60)
    log.info(f"VisEauOise - Predictions ML v{VERSION}")
    log.info(f"Modeles globaux : {', '.join(GLOBAL_MODELS.keys())}")
    log.info(f"Modeles locaux  : Prophet={'OK' if USE_PROPHET else 'off'}, SARIMA={'OK' if USE_SARIMA else 'off'}")
    log.info("=" * 60)

    # --- 1. Chargement des donnees ---
    log.info("[1/4] Chargement du master...")
    df = pd.read_csv(MASTER, low_memory=False)
    df["date_prelevement"] = pd.to_datetime(df["date_prelevement"], errors="coerce")
    df["resultat"] = pd.to_numeric(df["resultat"], errors="coerce")
    df["code_station"] = df["code_station"].apply(clean_code)
    df = df.dropna(subset=["date_prelevement", "resultat", "label_param"])
    log.info(f"   {len(df)} mesures | {df['code_station'].nunique()} stations")

    station_meta_cols = ["code_station", "libelle_station", "latitude", "longitude",
                         "libelle_commune", "nom_cours_eau"]
    station_static_cols = [c for c in df.columns
                           if c.startswith("pct_") or c.startswith("geol_") or c in ["pente_moy_deg"]]
    station_static = (
        df.sort_values("date_prelevement")
        [station_meta_cols + station_static_cols]
        .drop_duplicates("code_station", keep="last")
        .copy()
    )
    for col in ["latitude", "longitude"] + station_static_cols:
        if col in station_static.columns:
            station_static[col] = pd.to_numeric(station_static[col], errors="coerce")

    # --- 2. Meteo mensuelle ---
    log.info("[2/4] Aggregation mensuelle des variables hydro-meteo...")
    monthly_meteo = aggregate_monthly_meteo()
    meteo_ok = not monthly_meteo.empty
    if meteo_ok:
        log.info(f"   {len(monthly_meteo)} lignes mensuelles de meteo")
    else:
        log.warning("   Meteo indisponible")

    # --- 3. Init resultats ---
    resultats = {}
    for _, row in station_static.iterrows():
        resultats[row["code_station"]] = {
            "libelle_station": str(row.get("libelle_station") or row["code_station"]),
            "latitude": float(row["latitude"]) if pd.notna(row.get("latitude")) else None,
            "longitude": float(row["longitude"]) if pd.notna(row.get("longitude")) else None,
            "libelle_commune": "" if pd.isna(row.get("libelle_commune")) else str(row.get("libelle_commune")),
            "nom_cours_eau": "" if pd.isna(row.get("nom_cours_eau")) else str(row.get("nom_cours_eau")),
            "params": {},
        }

    # --- 4. Entrainement par parametre ---
    log.info("[3/4] Entrainement multi-modeles par parametre...")
    compteur_modeles = {}
    compteur_conf = {"haute": 0, "moyenne": 0, "faible": 0, "aucune": 0}
    incertitudes = []

    for param in PARAMS_CIBLES:
        df_param = df[df["label_param"] == param].copy()
        if df_param.empty:
            continue

        panel, feature_cols = build_monthly_panel(df_param, monthly_meteo, station_static, param)
        if panel.empty:
            continue

        log.info(f"  {param} — {panel['code_station'].nunique()} stations, {len(panel)} mois")

        global_bundles = train_all_global_models(panel, feature_cols, param)

        for code, st in panel.groupby("code_station"):
            st = st.sort_values("date_mois").copy()
            hist_obs = st[st["is_observed"] == 1][["date_mois", "resultat_obs"]].copy()
            if len(hist_obs) < MIN_POINTS_SERIE:
                continue

            historique = [
                {"date": row["date_mois"].strftime("%Y-%m"),
                 "valeur": round(float(row["resultat_obs"]), 3),
                 "qualite": score_qualite(param, float(row["resultat_obs"]))}
                for _, row in hist_obs.iterrows()
            ]

            latest_obs = st[st["is_observed"] == 1].iloc[-1]
            modeles = {}

            for model_name, bundle in global_bundles.items():
                preds = predict_global(bundle, latest_obs, param)
                eval_df = bundle["eval_reg"]
                station_mae = None
                if not eval_df.empty:
                    station_eval = eval_df[eval_df["code_station"] == code]
                    if not station_eval.empty:
                        station_mae = float(station_eval["abs_err"].mean())
                    else:
                        station_mae = float(eval_df["abs_err"].mean())
                if preds:
                    modeles[model_name] = {"preds": preds, "mae": station_mae}

            series_model = st.set_index("date_mois")["resultat_model"]
            series_obs = st.set_index("date_mois")["resultat_obs"]

            if len(hist_obs) >= MIN_POINTS_LOCAL:
                prophet_preds = forecast_prophet_monthly(series_model, HORIZON_LONG)
                prophet_mae = backtest_local_model(series_model, series_obs, forecast_prophet_monthly)
                if prophet_preds and prophet_mae is not None:
                    modeles["Prophet"] = {"preds": list(prophet_preds.values()), "mae": prophet_mae}

                sarima_preds = forecast_sarima_monthly(series_model, HORIZON_LONG)
                sarima_mae = backtest_local_model(series_model, series_obs, forecast_sarima_monthly)
                if sarima_preds and sarima_mae is not None:
                    modeles["SARIMA"] = {"preds": list(sarima_preds.values()), "mae": sarima_mae}

            if not modeles:
                continue

            meilleur = None
            meilleur_score = None
            for nom_modele, contenu in modeles.items():
                score = contenu["mae"]
                if score is None:
                    continue
                if meilleur_score is None or score < meilleur_score:
                    if nom_modele in ("Prophet", "SARIMA") and meilleur_score is not None:
                        if score < meilleur_score * GLOBAL_MARGIN:
                            meilleur, meilleur_score = nom_modele, score
                    else:
                        meilleur, meilleur_score = nom_modele, score

            if meilleur is None:
                meilleur = list(modeles.keys())[0]

            best_preds = modeles[meilleur]["preds"]

            first_global = next((n for n in GLOBAL_MODELS if n in modeles), None)
            if first_global:
                risk_map = {p["date"]: p.get("risque_depassement") for p in modeles[first_global]["preds"]}
                bool_map = {p["date"]: p.get("depassement_prevu") for p in modeles[first_global]["preds"]}
            else:
                risk_map, bool_map = {}, {}

            for pred in best_preds:
                pred["qualite"] = score_qualite(param, pred["valeur"])
                if pred.get("risque_depassement") is None and pred["date"] in risk_map:
                    pred["risque_depassement"] = risk_map[pred["date"]]
                    pred["depassement_prevu"] = bool_map[pred["date"]]

            tous_modeles_preds = {}
            tous_modeles_mae = {}
            for nom_modele, contenu in modeles.items():
                preds_modele = []
                for pred in contenu["preds"]:
                    pred_copy = dict(pred)
                    pred_copy["qualite"] = score_qualite(param, pred_copy["valeur"])
                    preds_modele.append(pred_copy)
                tous_modeles_preds[nom_modele] = preds_modele
                tous_modeles_mae[nom_modele] = round(float(contenu["mae"]), 4) if contenu["mae"] is not None else None

            ymoy = float(hist_obs["resultat_obs"].mean())
            conf = confiance_from_mae(meilleur_score, ymoy)
            incertitude = None
            if meilleur in global_bundles:
                horizon_maes = [v["mae"] for v in global_bundles[meilleur]["horizons"].values() if v["mae"] is not None]
                if horizon_maes:
                    incertitude = round(float(np.mean(horizon_maes)) / (abs(ymoy) + 1e-9) * 100, 1)

            compteur_modeles[meilleur] = compteur_modeles.get(meilleur, 0) + 1
            compteur_conf[conf] = compteur_conf.get(conf, 0) + 1
            if incertitude is not None:
                incertitudes.append(incertitude)

            backtesting = {}
            for model_name, bundle in global_bundles.items():
                eval_df = bundle["eval_reg"]
                if not eval_df.empty:
                    station_eval = eval_df[eval_df["code_station"] == code]
                    if not station_eval.empty:
                        backtesting[model_name] = {
                            str(h): round(float(v), 4)
                            for h, v in station_eval.groupby("horizon")["abs_err"].mean().items()
                        }

            resultats[code]["params"][param] = {
                "historique": historique,
                "meilleur_modele": meilleur,
                "confiance": conf,
                "incertitude_pct": incertitude,
                "predictions": best_preds,
                "tous_modeles_preds": tous_modeles_preds,
                "tous_modeles_mae": tous_modeles_mae,
                "meteo_utilisee": bool(meteo_ok and st.filter(regex="precip|temp|pluie").notna().any().any()),
                "depassement_modele": "GlobalClassifier" if first_global and first_global in modeles else None,
                "backtesting": backtesting,
                "stats": {
                    "min": round(float(hist_obs["resultat_obs"].min()), 3),
                    "max": round(float(hist_obs["resultat_obs"].max()), 3),
                    "moy": round(ymoy, 3),
                    "std": round(float(hist_obs["resultat_obs"].std(ddof=0)), 3),
                    "n": int(len(hist_obs)),
                },
            }

    # --- 5. Sauvegarde ---
    log.info("[4/4] Sauvegarde finale...")
    modeles_globaux = list(GLOBAL_MODELS.keys())
    payload = build_payload(resultats, meteo_ok, modeles_globaux, USE_PROPHET, USE_SARIMA)
    sortie_date = save_predictions(payload)

    taille_mb = SORTIE.stat().st_size / 1024 / 1024
    n_stations_ok = len([v for v in resultats.values() if v["params"]])
    n_params_ok = sum(len(v["params"]) for v in resultats.values())

    log.info("=" * 60)
    log.info(f"Predictions terminees - v{VERSION}")
    log.info("=" * 60)
    log.info(f"   Stations avec predictions : {n_stations_ok}/{len(resultats)}")
    log.info(f"   Combinaisons station x param: {n_params_ok}")
    log.info(f"   Taille JSON               : {taille_mb:.1f} MB")
    log.info(f"   Fichier principal         : {SORTIE}")
    log.info(f"   Archive datee             : {sortie_date}")
    log.info("")
    log.info("   Meilleurs modeles selectionnes :")
    for nom_modele, cnt in sorted(compteur_modeles.items(), key=lambda x: -x[1]):
        log.info(f"     {nom_modele:18s}: {cnt}")
    log.info("")
    log.info("   Niveaux de confiance :")
    for cle in ["haute", "moyenne", "faible", "aucune"]:
        log.info(f"     {cle:8s}: {compteur_conf.get(cle, 0)}")
    if incertitudes:
        log.info(f"   Incertitude moyenne      : {np.mean(incertitudes):.1f}%")
    log.info("")
    log.info(f"   Modeles globaux : {', '.join(modeles_globaux)}")
    log.info(f"   Prophet         : {'OK' if USE_PROPHET else 'desactive'}")
    log.info(f"   SARIMA          : {'OK' if USE_SARIMA else 'desactive'}")
    log.info(f"   Execute a       : {payload['meta']['run_at']}")
