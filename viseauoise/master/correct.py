"""
VisEauOise - master.correct
Corrige les communes manquantes et comble les trous meteo par climatologie.
"""

import pandas as pd

from viseauoise.config import load_config, resolve_path, setup_logging


def clean_code(value):
    return str(value).strip().lstrip("0") or "0"


def main():
    cfg = load_config()
    log = setup_logging(cfg, name="corriger_master")
    paths = cfg["paths"]

    master_path = resolve_path(paths["master_table"])
    slim_path = resolve_path(paths["analyses_slim"])

    log.info("=== Correction du Master Table ===")

    df = pd.read_csv(master_path, low_memory=False)
    df["code_station"] = df["code_station"].apply(clean_code)
    log.info(f"Avant : {len(df)} lignes | communes renseignees : {df['libelle_commune'].notna().sum()}")

    cols_slim = pd.read_csv(slim_path, nrows=1).columns.tolist()
    usecols = ["code_station"] + [
        c for c in ["libelle_commune", "libelle_departement", "nom_cours_eau", "libelle_station"]
        if c in cols_slim
    ]
    slim = pd.read_csv(slim_path, low_memory=False, usecols=usecols)
    slim["code_station"] = slim["code_station"].apply(clean_code)
    ref = slim.groupby("code_station").first().reset_index()

    for col in ["libelle_commune", "libelle_departement", "nom_cours_eau"]:
        if col in ref.columns:
            ref_col = ref[["code_station", col]].dropna(subset=[col])
            df = df.merge(ref_col.rename(columns={col: f"{col}_new"}), on="code_station", how="left")
            df[col] = df[col].fillna(df[f"{col}_new"])
            df = df.drop(columns=[f"{col}_new"])

    log.info(f"Apres communes : {df['libelle_commune'].notna().sum()}/{len(df)}")

    df["date_prelevement"] = pd.to_datetime(df["date_prelevement"], errors="coerce")
    df["mois"] = df["date_prelevement"].dt.month
    df["annee"] = df["date_prelevement"].dt.year

    meteo_cols = [
        c for c in [
            "precipitation_mm", "temp_max_c", "temp_min_c", "temp_moy_c",
            "amplitude_thermique_c", "pluie_cumul_3j", "pluie_cumul_7j",
            "pluie_cumul_14j", "pluie_cumul_30j", "pluie_jours_7j",
            "pluie_jours_30j", "pluie_intensite_7j", "temp_moy_7j",
            "temp_moy_30j", "amplitude_thermique_7j", "pluie_temp_ratio_30j",
            "jours_secs_consecutifs",
        ]
        if c in df.columns
    ]

    if meteo_cols:
        mask_no_meteo = df[meteo_cols[0]].isna()
        log.info(f"Lignes sans meteo avant : {mask_no_meteo.sum()}")

        code_meteo = "code_station_meteo" if "code_station_meteo" in df.columns else "code_station"
        df[code_meteo] = df[code_meteo].astype(str).str.strip()

        clim = (
            df[df[meteo_cols[0]].notna()]
            .groupby([code_meteo, "mois"])[meteo_cols]
            .mean()
            .reset_index()
        )

        df = df.merge(
            clim.add_suffix("_clim").rename(
                columns={f"{code_meteo}_clim": code_meteo, "mois_clim": "mois"}
            ),
            on=[code_meteo, "mois"],
            how="left",
        )

        for col in meteo_cols:
            col_clim = f"{col}_clim"
            if col_clim in df.columns:
                df[col] = df[col].fillna(df[col_clim])
                df = df.drop(columns=[col_clim])

        mask_no_meteo_after = df[meteo_cols[0]].isna()
        log.info(f"Lignes sans meteo apres  : {mask_no_meteo_after.sum()}")

    df.to_csv(master_path, index=False, encoding="utf-8-sig")
    log.info(f"Master table corrige sauvegarde : {master_path}")
    log.info(f"   Communes renseignees : {df['libelle_commune'].notna().sum()}/{len(df)}")
    if meteo_cols:
        log.info(f"   Meteo renseignee     : {df[meteo_cols[0]].notna().sum()}/{len(df)}")


if __name__ == "__main__":
    main()
