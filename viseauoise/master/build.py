"""
VisEauOise - master.build
Construit la table maitre en joignant analyses, meteo et metadata stations.
"""

import numpy as np
import pandas as pd

from viseauoise.config import load_config, resolve_path, get_params_cibles, setup_logging


def clean_code(value):
    return str(value).strip().lstrip("0") or "0"


def mapper_station_meteo(df_analyse, meteo_coords):
    mapping = {}
    stations_valides = df_analyse[["code_station", "latitude", "longitude"]].drop_duplicates("code_station")
    stations_valides = stations_valides.dropna(subset=["latitude", "longitude"])
    if meteo_coords.empty:
        return mapping
    for _, row in stations_valides.iterrows():
        dists = np.sqrt(
            (meteo_coords["latitude"] - row["latitude"]) ** 2
            + (meteo_coords["longitude"] - row["longitude"]) ** 2
        )
        if len(dists) > 0:
            mapping[row["code_station"]] = meteo_coords.iloc[dists.values.argmin()]["code_station"]
    return mapping


def main():
    cfg = load_config()
    log = setup_logging(cfg, name="master")
    paths = cfg["paths"]
    PARAMS = get_params_cibles(cfg)

    stations_csv = resolve_path(paths["stations"])
    meteo_csv = resolve_path(paths["meteo_stations"])
    analyses_csv = resolve_path(paths["analyses_slim"])
    sortie = resolve_path(paths["master_table"])

    log.info("=== Construction du Master Table ===")

    log.info("Chargement des fichiers...")
    stations = pd.read_csv(stations_csv)
    meteo = pd.read_csv(meteo_csv, low_memory=False)
    analyses = pd.read_csv(analyses_csv, low_memory=False)
    log.info(f"  Stations : {len(stations)} | Meteo : {len(meteo)} | Analyses : {len(analyses)}")

    log.info("Nettoyage des analyses...")
    analyses["code_station"] = analyses["code_station"].apply(clean_code)
    analyses["date_prelevement"] = pd.to_datetime(analyses["date_prelevement"], errors="coerce")
    analyses = analyses.dropna(subset=["date_prelevement"])
    analyses["resultat"] = pd.to_numeric(analyses["resultat"], errors="coerce")
    analyses = analyses.dropna(subset=["resultat"])

    analyses["code_parametre"] = analyses["code_parametre"].astype(str)
    analyses = analyses[analyses["code_parametre"].isin(PARAMS.keys())].copy()
    analyses["label_param"] = analyses["code_parametre"].map(PARAMS)

    analyses["date_str"] = analyses["date_prelevement"].dt.strftime("%Y-%m-%d")
    analyses = (
        analyses.groupby(["code_station", "date_str", "label_param"], as_index=False)
        .agg(resultat=("resultat", "median"))
        .rename(columns={"date_str": "date_prelevement"})
    )
    analyses["date_prelevement"] = pd.to_datetime(analyses["date_prelevement"], errors="coerce")
    log.info(f"  {len(analyses)} lignes | {analyses['code_station'].nunique()} stations")

    log.info("Ajout des coordonnees et informations stationnelles...")
    coords = pd.read_csv(
        analyses_csv, low_memory=False,
        usecols=["code_station", "libelle_station", "latitude", "longitude"],
    ).drop_duplicates("code_station")
    coords["code_station"] = coords["code_station"].apply(clean_code)
    coords["latitude"] = pd.to_numeric(coords["latitude"], errors="coerce")
    coords["longitude"] = pd.to_numeric(coords["longitude"], errors="coerce")
    analyses = analyses.merge(coords, on="code_station", how="left")

    stations["code_station"] = stations["code_station"].apply(clean_code)
    cols_stations = [c for c in ["code_station", "libelle_commune", "libelle_departement", "nom_cours_eau"]
                     if c in stations.columns]
    analyses = analyses.merge(stations[cols_stations], on="code_station", how="left")

    slim_header = pd.read_csv(analyses_csv, nrows=1).columns.tolist()
    usecols = ["code_station"] + [c for c in ["libelle_commune", "libelle_departement", "nom_cours_eau"] if c in slim_header]
    slim_extra = pd.read_csv(analyses_csv, low_memory=False, usecols=usecols)
    slim_extra["code_station"] = slim_extra["code_station"].apply(clean_code)
    for col in [c for c in ["libelle_commune", "libelle_departement", "nom_cours_eau"] if c in slim_extra.columns]:
        ref = slim_extra[["code_station", col]].dropna().drop_duplicates("code_station")
        ref = ref.rename(columns={col: f"{col}_fill"})
        analyses = analyses.merge(ref, on="code_station", how="left")
        analyses[col] = analyses[col].fillna(analyses[f"{col}_fill"])
        analyses = analyses.drop(columns=[f"{col}_fill"])

    log.info(f"  Communes renseignees : {analyses['libelle_commune'].notna().sum()}/{len(analyses)}")

    log.info("Jointure meteo et hydro-meteo...")
    meteo["code_station"] = meteo["code_station"].apply(clean_code)
    meteo["date"] = pd.to_datetime(meteo["date"], errors="coerce")
    meteo = meteo.dropna(subset=["date"])
    meteo["latitude"] = pd.to_numeric(meteo["latitude"], errors="coerce")
    meteo["longitude"] = pd.to_numeric(meteo["longitude"], errors="coerce")

    meteo_cols_base = {"code_station", "libelle_station", "latitude", "longitude", "date"}
    meteo_feature_cols = [c for c in meteo.columns if c not in meteo_cols_base]

    meteo_exact = meteo[["code_station", "date"] + meteo_feature_cols].copy()
    meteo_exact["date_key"] = meteo_exact["date"].dt.strftime("%Y-%m-%d")

    analyses["date_key"] = analyses["date_prelevement"].dt.strftime("%Y-%m-%d")
    analyses["code_station_meteo"] = analyses["code_station"]

    analyses = analyses.merge(
        meteo_exact.drop(columns=["date"]),
        on=["code_station", "date_key"],
        how="left",
    )

    avec_meteo = analyses[meteo_feature_cols[0]].notna().sum() if meteo_feature_cols else 0
    log.info(f"  Lignes avec meteo directe : {avec_meteo}/{len(analyses)}")

    if meteo_feature_cols:
        mask = analyses[meteo_feature_cols[0]].isna()
    else:
        mask = pd.Series(False, index=analyses.index)

    if mask.sum() > 0:
        log.info(f"  Recherche meteo approchee pour {mask.sum()} lignes...")
        meteo_coords = meteo[["code_station", "latitude", "longitude"]].drop_duplicates("code_station").dropna()
        mapping = mapper_station_meteo(analyses[mask], meteo_coords)
        meteo_idx = meteo_exact.drop(columns=["date"]).set_index(["code_station", "date_key"])

        for cs_analyse, cs_meteo in mapping.items():
            idx_station = (analyses["code_station"] == cs_analyse) & mask
            for i in analyses[idx_station].index:
                key = (cs_meteo, analyses.at[i, "date_key"])
                if key not in meteo_idx.index:
                    continue
                meteo_row = meteo_idx.loc[key]
                if isinstance(meteo_row, pd.DataFrame):
                    meteo_row = meteo_row.iloc[0]
                for col in meteo_feature_cols:
                    if pd.isna(analyses.at[i, col]):
                        analyses.at[i, col] = meteo_row[col]
                analyses.at[i, "code_station_meteo"] = cs_meteo

        avec_meteo_final = analyses[meteo_feature_cols[0]].notna().sum()
        log.info(f"  Lignes avec meteo apres approche : {avec_meteo_final}/{len(analyses)}")

    log.info("Variables temporelles...")
    analyses["annee"] = analyses["date_prelevement"].dt.year
    analyses["mois"] = analyses["date_prelevement"].dt.month
    analyses["trimestre"] = analyses["date_prelevement"].dt.quarter
    analyses["saison"] = analyses["mois"].map({
        12: "Hiver", 1: "Hiver", 2: "Hiver",
        3: "Printemps", 4: "Printemps", 5: "Printemps",
        6: "Ete", 7: "Ete", 8: "Ete",
        9: "Automne", 10: "Automne", 11: "Automne",
    })

    analyses = analyses.drop(columns=["date_key"], errors="ignore")

    sortie.parent.mkdir(parents=True, exist_ok=True)
    analyses.to_csv(sortie, index=False, encoding="utf-8-sig")

    log.info("Master Table sauvegarde !")
    log.info(f"   Lignes              : {len(analyses)}")
    log.info(f"   Stations            : {analyses['code_station'].nunique()}")
    if meteo_feature_cols:
        log.info(f"   Avec meteo          : {analyses[meteo_feature_cols[0]].notna().sum()} lignes")
    log.info(f"   Communes renseignees: {analyses['libelle_commune'].notna().sum()} lignes")
    log.info(f"   Variables meteo     : {len(meteo_feature_cols)} colonnes")
    log.info(f"   Periode             : {analyses['date_prelevement'].min().date()} -> "
             f"{analyses['date_prelevement'].max().date()}")
    log.info("Mesures par parametre :")
    log.info(analyses["label_param"].value_counts().to_string())


if __name__ == "__main__":
    main()
