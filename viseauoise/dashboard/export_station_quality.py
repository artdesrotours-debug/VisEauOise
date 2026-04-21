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
    raise NotImplementedError


def score_regularity(active_months: int, total_months: int) -> int:
    """0-100 selon la part de mois actifs entre premiere et derniere mesure."""
    raise NotImplementedError


def score_depth(years: float) -> int:
    """0-100 selon le nb d'annees entre premiere et derniere mesure."""
    raise NotImplementedError


def composite_score(criteria_scores: dict, volume_value: int) -> int:
    """Moyenne ponderee des 5 sous-scores. Plafonnee a 19 si volume_value < 10."""
    raise NotImplementedError


def grade_from_score(score: int) -> str:
    """A/B/C/D/E selon les seuils 80/60/40/20."""
    raise NotImplementedError


def stars_from_score(score: int) -> int:
    """0..5 etoiles. 0 uniquement si score = 0 exact."""
    raise NotImplementedError


def color_from_score(score: int) -> str:
    """'green-dark' / 'green' / 'orange' / 'red-light' / 'red'."""
    raise NotImplementedError
