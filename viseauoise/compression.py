"""
VisEauOise - compression
Compression et deduplication des analyses brutes (Hub'Eau + ADES).
"""

import sys

import pandas as pd

from viseauoise.config import load_config, resolve_path, setup_logging


def main():
    cfg = load_config()
    log = setup_logging(cfg, name="compression")
    paths = cfg["paths"]
    chunk_size = cfg["compression"]["chunk_size"]

    fichiers_entree = [
        resolve_path(paths["analyses_enrichies"]),
        resolve_path(paths["analyses_brutes"]),
    ]
    sortie = resolve_path(paths["analyses_slim"])

    log.info("=" * 60)
    log.info("Compression des fichiers analyses (v2)")
    log.info("=" * 60)

    if sortie.exists():
        sortie.unlink()
        log.info(f"  Ancien fichier supprime : {sortie}")

    fichiers = [f for f in fichiers_entree if f.exists()]
    if not fichiers:
        log.error("Aucun fichier d'analyses trouve.")
        log.error(f"  Cherche dans : {fichiers_entree}")
        sys.exit(1)

    log.info(f"  Fichiers a traiter : {len(fichiers)}")
    for fichier in fichiers:
        taille_mb = fichier.stat().st_size / 1024 / 1024
        log.info(f"    {fichier.name} - {taille_mb:.0f} Mo")

    COLS_UTILES = [
        "code_station", "libelle_station", "date_prelevement",
        "code_parametre", "libelle_parametre", "nom_parametre_clean",
        "resultat", "symbole_unite", "latitude", "longitude",
        "libelle_qualification",
    ]

    total_lignes = 0
    chunks_traites = 0

    for fichier in fichiers:
        log.info(f"  Lecture de {fichier.name}...")

        for chunk in pd.read_csv(fichier, low_memory=False, chunksize=chunk_size):
            cols_presentes = [c for c in COLS_UTILES if c in chunk.columns]
            chunk = chunk[cols_presentes].copy()

            for col in COLS_UTILES:
                if col not in chunk.columns:
                    chunk[col] = pd.NA

            chunk["resultat"] = pd.to_numeric(chunk["resultat"], errors="coerce")
            chunk = chunk.dropna(subset=["resultat"])
            chunk["date_prelevement"] = pd.to_datetime(chunk["date_prelevement"], errors="coerce")
            chunk = chunk.dropna(subset=["date_prelevement"])
            chunk["code_station"] = chunk["code_station"].astype(str).str.strip()
            chunk["code_parametre"] = chunk["code_parametre"].astype(str).str.strip()
            chunk = chunk[COLS_UTILES]

            mode = "a" if sortie.exists() else "w"
            header = not sortie.exists()
            chunk.to_csv(sortie, mode=mode, header=header, index=False, encoding="utf-8-sig")

            chunks_traites += 1
            total_lignes += len(chunk)

            if chunks_traites % 5 == 0:
                taille = sortie.stat().st_size / 1024 / 1024
                log.info(f"    {total_lignes:,} lignes - {taille:.0f} Mo")

    log.info("  Deduplication en cours...")
    df = pd.read_csv(sortie, low_memory=False)
    avant = len(df)
    df = df.drop_duplicates(subset=["code_station", "date_prelevement", "code_parametre"])
    df = df.sort_values(["code_station", "date_prelevement", "code_parametre"])
    apres = len(df)
    df.to_csv(sortie, index=False, encoding="utf-8-sig")

    taille_sortie = sortie.stat().st_size / 1024 / 1024
    log.info("Compression terminee !")
    log.info(f"   Lignes avant dedup : {avant:,}")
    log.info(f"   Lignes apres dedup : {apres:,}")
    log.info(f"   Doublons supprimes : {avant - apres:,}")
    log.info(f"   Taille finale      : {taille_sortie:.0f} Mo")

    stations = df["code_station"].astype(str).nunique()
    params = df["nom_parametre_clean"].nunique() if "nom_parametre_clean" in df.columns else "?"
    log.info(f"   Stations uniques   : {stations}")
    log.info(f"   Parametres uniques : {params}")

    if "nom_parametre_clean" in df.columns:
        log.info("  Mesures par parametre :")
        log.info(df["nom_parametre_clean"].value_counts().to_string())


if __name__ == "__main__":
    main()
