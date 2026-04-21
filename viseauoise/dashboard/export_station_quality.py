"""
VisEauOise - dashboard.export_station_quality

Calcule un indice de fiabilite par station (0-100) a partir de 5 criteres
(volume, couverture parametres, recence, regularite, profondeur
historique) et exporte le resultat dans dashboard/station_quality.json.

Source : data/processed/master_table.csv. La liste canonique des 32
parametres est lue dans config.yaml (section `parametres`).
"""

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
