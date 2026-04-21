"""
VisEauOise - dashboard.export_station_quality

Calcule un indice de fiabilite par station (0-100) a partir de 5 criteres
(volume, couverture parametres, recence, regularite, profondeur
historique) et exporte le resultat dans dashboard/station_quality.json.

Source : data/processed/master_table.csv. La liste canonique des 32
parametres est lue dans config.yaml (section `parametres`).
"""

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from viseauoise.config import load_config, resolve_path, get_params_cibles, setup_logging


WEIGHTS = {
    "volume": 0.25,
    "coverage": 0.25,
    "recency": 0.20,
    "regularity": 0.20,
    "depth": 0.10,
}


def score_volume(n: int) -> int:
    """0-100 a partir du nb total de mesures toutes parametres confondus."""
    if n < 100:
        return 0
    if n < 500:
        return 25
    if n < 2000:
        return 50
    if n < 5000:
        return 75
    return 100


def score_coverage(n_params: int) -> int:
    """0-100 a partir du nb de parametres distincts parmi les 32 officiels."""
    if n_params < 5:
        return 0
    if n_params < 10:
        return 30
    if n_params < 20:
        return 60
    if n_params < 30:
        return 85
    return 100


def score_recency(last_date, today):
    """0-100 selon l'age (en jours) de la derniere mesure. `last_date` peut etre None."""
    if last_date is None:
        return 0
    days = (today - last_date).days
    if days >= 5 * 365:
        return 0
    if days >= 2 * 365:
        return 40
    if days >= 365:
        return 70
    if days >= 180:
        return 90
    return 100


def score_regularity(active_months: int, total_months: int) -> int:
    """0-100 selon la part de mois actifs entre premiere et derniere mesure."""
    if total_months <= 0:
        return 0
    ratio = active_months / total_months
    if ratio < 0.20:
        return 0
    if ratio < 0.40:
        return 40
    if ratio < 0.60:
        return 70
    return 100


def score_depth(years: float) -> int:
    """0-100 selon le nb d'annees entre premiere et derniere mesure."""
    if years < 1:
        return 0
    if years < 3:
        return 30
    if years < 10:
        return 70
    return 100


def composite_score(criteria_scores: dict, volume_value: int) -> int:
    """Moyenne ponderee des 5 sous-scores. Plafonnee a 19 si volume_value < 10."""
    raw = sum(WEIGHTS[k] * criteria_scores[k] for k in WEIGHTS)
    result = round(raw)
    if volume_value < 10:
        return min(result, 19)
    return result


def grade_from_score(score: int) -> str:
    """A/B/C/D/E selon les seuils 80/60/40/20."""
    if score >= 80:
        return "A"
    if score >= 60:
        return "B"
    if score >= 40:
        return "C"
    if score >= 20:
        return "D"
    return "E"


def stars_from_score(score: int) -> int:
    """0..5 etoiles. 0 uniquement si score = 0 exact."""
    if score == 0:
        return 0
    if score < 20:
        return 1
    if score < 40:
        return 2
    if score < 60:
        return 3
    if score < 80:
        return 4
    return 5


def color_from_score(score: int) -> str:
    """'green-dark' / 'green' / 'orange' / 'red-light' / 'red'."""
    if score >= 80:
        return "green-dark"
    if score >= 60:
        return "green"
    if score >= 40:
        return "orange"
    if score >= 20:
        return "red-light"
    return "red"


def compute_station_quality(df: pd.DataFrame, today: datetime, official_params: set) -> dict:
    """Calcule le dict complet de qualite pour une station.

    `df` doit contenir au minimum les colonnes `date_prelevement` (str 'YYYY-MM-DD'
    ou vide) et `label_param`. Les dates invalides ou vides sont tolerees et
    ignorees pour les criteres Recence / Regularite / Profondeur.
    """
    volume_value = len(df)
    param_set = set(df["label_param"]) & official_params if not df.empty else set()
    coverage_value = len(param_set)

    # Dates valides uniquement (parseable en YYYY-MM-DD, non vides)
    dates = pd.to_datetime(df["date_prelevement"], errors="coerce", format="%Y-%m-%d") \
        if not df.empty else pd.Series([], dtype="datetime64[ns]")
    dates = dates.dropna()

    if len(dates) == 0:
        last_date = None
        first_date = None
        depth_years = 0.0
        active_months = 0
        total_months = 0
        recency_value_label = "Aucune mesure"
    else:
        last_date = dates.max().to_pydatetime()
        first_date = dates.min().to_pydatetime()
        depth_years = (last_date - first_date).days / 365.25
        months = dates.dt.to_period("M").unique()
        active_months = len(months)
        total_months = max(
            1,
            (last_date.year - first_date.year) * 12 + (last_date.month - first_date.month) + 1,
        )
        recency_value_label = last_date.strftime("%Y-%m")

    vol_s = score_volume(volume_value)
    cov_s = score_coverage(coverage_value)
    rec_s = score_recency(last_date, today)
    reg_s = score_regularity(active_months, total_months)
    dep_s = score_depth(depth_years)

    total = composite_score(
        {"volume": vol_s, "coverage": cov_s, "recency": rec_s,
         "regularity": reg_s, "depth": dep_s},
        volume_value=volume_value,
    )

    return {
        "score": total,
        "grade": grade_from_score(total),
        "stars": stars_from_score(total),
        "color": color_from_score(total),
        "criteria": {
            "volume": {
                "value": volume_value,
                "score": vol_s,
                "label": f"{volume_value} mesures",
            },
            "coverage": {
                "value": coverage_value,
                "score": cov_s,
                "label": f"{coverage_value} / 32 parametres",
            },
            "recency": {
                "value": recency_value_label,
                "score": rec_s,
                "label": "Aucune date valide" if last_date is None else _recency_label(rec_s),
            },
            "regularity": {
                "value": round(active_months / total_months, 2) if total_months else 0,
                "score": reg_s,
                "label": f"{active_months} / {total_months} mois actifs" if total_months else "Pas de mesures",
            },
            "depth": {
                "value": round(depth_years, 1),
                "score": dep_s,
                "label": f"{depth_years:.1f} ans d'historique" if depth_years > 0 else "Moins d'un an",
            },
        },
    }


def _recency_label(recency_score: int) -> str:
    return {
        100: "Mesure recente (< 6 mois)",
        90:  "Mesure recente (6-12 mois)",
        70:  "Mesure 1-2 ans",
        40:  "Mesure 2-5 ans",
        0:   "Aucune mesure recente (> 5 ans)",
    }.get(recency_score, "")


def _load_official_params_from_config() -> set:
    cfg = load_config()
    return set(get_params_cibles(cfg).values())


def main(master_csv_path=None, output_path=None, official_params=None, today=None):
    """Lit master_table.csv, calcule la qualite de chaque station, ecrit un JSON."""
    cfg = load_config()
    log = setup_logging(cfg, name="export_station_quality")

    if master_csv_path is None:
        master_csv_path = str(resolve_path(cfg["paths"]["master_table"]))
    if output_path is None:
        output_path = str(resolve_path("dashboard/station_quality.json"))
    if official_params is None:
        official_params = _load_official_params_from_config()
    if today is None:
        today = datetime.now()

    log.info("Lecture %s", master_csv_path)
    df = pd.read_csv(master_csv_path, dtype={"code_station": str}, low_memory=False)
    if "date_prelevement" in df.columns:
        df["date_prelevement"] = df["date_prelevement"].astype(str).str.slice(0, 10)
    # Normalisation : NaN -> "", strip des espaces eventuels (codes Hubeau parfois
    # paddes). Le garde-fou ci-dessous couvre ainsi vide, "nan", et espaces seuls.
    if "code_station" in df.columns:
        df["code_station"] = df["code_station"].fillna("").astype(str).str.strip()

    stations_out = {}
    for code, sub in df.groupby("code_station", sort=False):
        if not code or code == "nan":
            continue
        stations_out[code] = compute_station_quality(
            sub[["date_prelevement", "label_param"]].reset_index(drop=True),
            today=today,
            official_params=official_params,
        )

    payload = {
        "generated_at": today.strftime("%Y-%m-%d"),
        "weights": WEIGHTS,
        "stations": stations_out,
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    log.info("Ecrit %s (%d stations)", output_path, len(stations_out))
