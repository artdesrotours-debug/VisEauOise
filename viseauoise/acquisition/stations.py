"""
VisEauOise - acquisition.stations
Recupere les stations de qualite des eaux de surface depuis l'API Hub'Eau v2.
"""

import requests
import pandas as pd

from viseauoise.config import load_config, resolve_path, setup_logging


def main():
    cfg = load_config()
    log = setup_logging(cfg, name="stations")

    url = cfg["api"]["hubeau_stations"]
    sortie = resolve_path(cfg["paths"]["stations"])
    zone = cfg["zone"]

    log.info("Recuperation des stations en cours...")

    params = {
        "latitude": zone["latitude"],
        "longitude": zone["longitude"],
        "distance": zone["rayon_km"],
        "size": 1000,
        "page": 1,
        "format": "json",
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        stations = data.get("data", [])
        total = data.get("count", 0)
        log.info(f"{total} stations disponibles, {len(stations)} recuperees.")

        if stations:
            df = pd.DataFrame(stations)
            colonnes_utiles = [
                "code_station", "libelle_station",
                "longitude", "latitude",
                "libelle_commune", "libelle_departement",
                "nom_cours_eau",
                "date_ouverture_station", "date_fermeture_station",
            ]
            colonnes_presentes = [c for c in colonnes_utiles if c in df.columns]
            df = df[colonnes_presentes]

            sortie.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(sortie, index=False, encoding="utf-8-sig")
            log.info(f"Fichier sauvegarde : {sortie}")
            log.info(f"Apercu :\n{df.head(10).to_string()}")
        else:
            log.warning("Aucune station trouvee.")

    except Exception as e:
        log.error(f"Erreur : {e}")


if __name__ == "__main__":
    main()
