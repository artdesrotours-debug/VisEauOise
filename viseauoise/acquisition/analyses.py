"""
VisEauOise - acquisition.analyses (v2.0 - enrichi)
Recupere l'historique des analyses de qualite des eaux depuis Hub'Eau et ADES.

Systeme de reprise : en cas de coupure, relancez le script,
il reprend exactement la ou il s'est arrete.
"""

import time

import pandas as pd
import requests

from viseauoise.config import load_config, resolve_path, get_params_cibles, setup_logging

# --- Configuration ---
CFG = load_config()
PATHS = CFG["paths"]

RAW_DIR = resolve_path(PATHS["raw_dir"])
SORTIE = resolve_path(PATHS["analyses_brutes"])
SORTIE_ADES = resolve_path(PATHS["ades"])
PROGRESSION = resolve_path(PATHS["progression_analyses"])

URL_HUBEAU = CFG["api"]["hubeau_analyses"]
URL_ADES = CFG["api"]["ades_analyses"]

PARAMS_CIBLES = get_params_cibles(CFG)
ANNEES = list(range(CFG["temporal"]["annee_debut"], CFG["temporal"]["annee_fin"]))
DEPARTEMENTS = CFG["zone"]["departements"]

RAW_DIR.mkdir(parents=True, exist_ok=True)

log = setup_logging(CFG, name="acquisition", log_file=str(resolve_path(PATHS["acquisition_log"])))


# --- Fonctions ---

def charger_progression():
    """Charge l'etat d'avancement pour reprendre en cas de coupure."""
    if PROGRESSION.exists():
        try:
            prog = pd.read_csv(PROGRESSION)
            cols_attendues = {"departement", "code_param", "annee"}
            if cols_attendues.issubset(prog.columns):
                return set(zip(
                    prog["departement"].astype(str),
                    prog["code_param"].astype(str),
                    prog["annee"].astype(str),
                ))
            else:
                log.warning(f"  Fichier de progression ancien format (colonnes: {prog.columns.tolist()})")
                log.warning("  Suppression pour repartir proprement...")
                PROGRESSION.unlink()
                if SORTIE.exists():
                    SORTIE.unlink()
                    log.warning("  Ancien fichier analyses supprime aussi.")
                return set()
        except Exception as e:
            log.warning(f"  Erreur lecture progression ({e}) -> repartir de zero")
            PROGRESSION.unlink()
            return set()
    return set()


def telecharger_combinaison(dept, code_param, nom_param, annee):
    """Telecharge toutes les pages d'une combinaison dept x param x annee."""
    date_debut = f"{annee}-01-01"
    date_fin = f"{annee}-12-31"
    page = 1
    donnees = []

    while True:
        params = {
            "code_departement": dept,
            "code_param": code_param,
            "date_debut_prelevement": date_debut,
            "date_fin_prelevement": date_fin,
            "size": 1000,
            "page": page,
            "format": "json",
        }
        try:
            r = requests.get(URL_HUBEAU, params=params, timeout=60)
            if r.status_code in [200, 206]:
                data = r.json()
                rows = data.get("data", [])
                count = data.get("count", 0)
                donnees.extend(rows)
                if len(donnees) >= count or len(rows) == 0:
                    break
                page += 1
                time.sleep(0.2)
            elif r.status_code == 204:
                break
            elif r.status_code == 429:
                log.warning("  Rate limit - pause 30s")
                time.sleep(30)
            else:
                log.warning(f"  Statut {r.status_code} - {dept}/{nom_param}/{annee}")
                break
        except Exception as e:
            log.error(f"  Erreur {dept}/{nom_param}/{annee} : {e}")
            time.sleep(5)
            break

    return donnees


def sauvegarder_donnees(donnees, nom_param):
    """Ajoute un lot de donnees dans le CSV principal."""
    if not donnees:
        return 0
    df = pd.DataFrame(donnees)
    df["nom_parametre_clean"] = nom_param
    mode = "a" if SORTIE.exists() else "w"
    header = not SORTIE.exists()
    df.to_csv(SORTIE, mode=mode, header=header, index=False, encoding="utf-8-sig")
    return len(df)


def enregistrer_progression(dept, code_param, nom_param, annee, nb_lignes):
    """Note qu'une combinaison a ete traitee (pour reprise)."""
    row = pd.DataFrame([{
        "departement": dept, "code_param": code_param,
        "nom_param": nom_param, "annee": annee, "nb_lignes": nb_lignes,
    }])
    mode = "a" if PROGRESSION.exists() else "w"
    header = not PROGRESSION.exists()
    row.to_csv(PROGRESSION, mode=mode, header=header, index=False)


def telecharger_hubeau():
    log.info("=" * 60)
    log.info("ETAPE 1 - Hub'Eau (eaux de surface)")
    log.info(f"  {len(PARAMS_CIBLES)} parametres x {len(ANNEES)} annees x {len(DEPARTEMENTS)} dept")
    log.info("=" * 60)

    deja_faits = charger_progression()
    if deja_faits:
        log.info(f"  Reprise : {len(deja_faits)} combinaisons deja telechargees.")

    total_combis = len(DEPARTEMENTS) * len(PARAMS_CIBLES) * len(ANNEES)
    compteur = 0
    total_lignes = 0

    for dept in DEPARTEMENTS:
        for code_param, nom_param in PARAMS_CIBLES.items():
            for annee in ANNEES:
                compteur += 1
                cle = (dept, code_param, str(annee))
                if cle in deja_faits:
                    continue

                donnees = telecharger_combinaison(dept, code_param, nom_param, annee)
                nb = sauvegarder_donnees(donnees, nom_param)
                enregistrer_progression(dept, code_param, nom_param, annee, nb)
                total_lignes += nb

                if compteur % 20 == 0:
                    pct = round(compteur / total_combis * 100, 1)
                    log.info(f"  {compteur}/{total_combis} ({pct}%) - "
                             f"{total_lignes:,} lignes - {nom_param} {annee}")
                time.sleep(0.3)

    log.info(f"Hub'Eau termine : {total_lignes:,} lignes")
    return total_lignes


def telecharger_ades():
    log.info("=" * 60)
    log.info("ETAPE 2 - ADES (eaux souterraines)")
    log.info("=" * 60)

    params_nappe = {
        "1340": "Nitrates_nappe",
        "1107": "Glyphosate_nappe",
        "1263": "Diuron_nappe",
        "1108": "AMPA_nappe",
    }

    if SORTIE_ADES.exists():
        SORTIE_ADES.unlink()

    total = 0
    for code_param, nom in params_nappe.items():
        log.info(f"  {nom}...")
        page = 1
        all_rows = []

        while True:
            try:
                r = requests.get(URL_ADES, params={
                    "code_departement": "60",
                    "code_param": code_param,
                    "date_debut_prelevement": f"{CFG['temporal']['annee_debut']}-01-01",
                    "date_fin_prelevement": f"{CFG['temporal']['annee_fin']}-12-31",
                    "size": 1000, "page": page, "format": "json",
                }, timeout=60)

                if r.status_code in [200, 206]:
                    data = r.json()
                    rows = data.get("data", [])
                    count = data.get("count", 0)
                    all_rows.extend(rows)
                    if len(all_rows) >= count or len(rows) == 0:
                        break
                    page += 1
                    time.sleep(0.3)
                elif r.status_code == 204:
                    break
                else:
                    log.warning(f"  ADES statut {r.status_code} pour {nom}")
                    break
            except Exception as e:
                log.error(f"  ADES erreur {nom}: {e}")
                break

        if all_rows:
            df = pd.DataFrame(all_rows)
            df["nom_parametre_clean"] = nom
            mode = "a" if SORTIE_ADES.exists() else "w"
            header = not SORTIE_ADES.exists()
            df.to_csv(SORTIE_ADES, mode=mode, header=header, index=False, encoding="utf-8-sig")
            total += len(all_rows)
            log.info(f"    -> {len(all_rows)} mesures")
        else:
            log.info("    -> aucune donnee")
        time.sleep(1)

    log.info(f"ADES termine : {total} mesures")


def resume():
    log.info("=" * 60)
    log.info("RESUME")
    log.info("=" * 60)

    if SORTIE.exists():
        stations, params, total = set(), set(), 0
        for chunk in pd.read_csv(SORTIE, low_memory=False, chunksize=50000):
            stations.update(chunk["code_station"].astype(str).unique())
            params.update(chunk["nom_parametre_clean"].unique())
            total += len(chunk)
        log.info(f"  Hub'Eau : {total:,} lignes | {len(stations)} stations | {len(params)} parametres")
        log.info(f"  Taille  : {SORTIE.stat().st_size / 1024 / 1024:.0f} Mo")

    if SORTIE_ADES.exists():
        df_a = pd.read_csv(SORTIE_ADES, low_memory=False)
        log.info(f"  ADES    : {len(df_a):,} lignes")

    log.info("Prochaine etape : python scripts/05_compresser_analyses_v2.py")


def main():
    log.info("VisEauOise - Acquisition des donnees v2.0\n")
    telecharger_hubeau()
    telecharger_ades()
    resume()


if __name__ == "__main__":
    main()
