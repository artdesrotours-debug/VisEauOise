# Indicateur de fiabilité par station + fix série temporelle — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the broken Exploration time series (points only, no line) and add a 5-criteria data-quality indicator per station (stars in selects + detailed stat-card in Exploration + revamped ranking in Paramètres tab).

**Architecture:**
- One-line fix in `dashboard/analyse.html` for the Chart.js `spanGaps` bug.
- New Python module `viseauoise/dashboard/export_station_quality.py` with pure scoring functions (TDD-friendly) + `main()` that reads `master_table.csv` and writes `dashboard/station_quality.json`.
- Thin entry point `scripts/09_export_station_quality.py` (follows existing pattern from `08_export_dashboard_config.py`).
- Three UI insertions in `dashboard/analyse.html` (load JSON, star prefix in 5 `<select>`s, stat-card, replacement ranking table).

**Tech Stack:** Python 3.11 (pandas, PyYAML), pytest, vanilla JS, Chart.js (already loaded).

**Spec reference:** [docs/superpowers/specs/2026-04-21-station-quality-indicator-design.md](../specs/2026-04-21-station-quality-indicator-design.md)

---

## File Structure

**Created:**
- `viseauoise/dashboard/export_station_quality.py` — scoring logic + JSON export
- `scripts/09_export_station_quality.py` — thin entry point
- `tests/test_station_quality.py` — pytest unit tests
- `dashboard/station_quality.json` — generated output (not hand-written)

**Modified:**
- `dashboard/analyse.html` — bug fix + JSON load + 3 UI insertions
- `README.md` — pipeline step added

---

## Task 1: Fix bug série temporelle (ship standalone)

**Files:**
- Modify: `dashboard/analyse.html:945` (inside `drawHistorique()`, dataset options)

- [ ] **Step 1: Open file and locate the Chart.js dataset in `drawHistorique`**

Find this block (around line 940-946):
```js
datasets: [{
  label: labelStr, data: tl.vals,
  borderColor: color, backgroundColor: color + '12',
  pointRadius: 2.5, pointBackgroundColor: color,
  tension: 0.35, fill: true, borderWidth: 2,
  spanGaps: false,
}],
```

- [ ] **Step 2: Replace `spanGaps: false` with `spanGaps: true`**

```js
datasets: [{
  label: labelStr, data: tl.vals,
  borderColor: color, backgroundColor: color + '12',
  pointRadius: 2.5, pointBackgroundColor: color,
  tension: 0.35, fill: true, borderWidth: 2,
  spanGaps: true,
}],
```

- [ ] **Step 3: Manual verification in browser**

Run: `python -m http.server 8000 --directory C:/VisEauOise` (or open `dashboard/analyse.html` directly).
Open `http://localhost:8000/dashboard/analyse.html`.
Expected:
- On Exploration tab, select a station with known sparse data (e.g. any pesticide parameter on a small station) — visible line connects points, not just dots.
- Grey shaded zones (gaps ≥ 3 months) are still drawn by `gapShader` plugin.
- Points at real measurement months remain visible (pointRadius = 2.5).

- [ ] **Step 4: Commit**

```bash
cd C:/VisEauOise && git add dashboard/analyse.html && git commit -m "fix(dashboard): série temporelle continue sur Exploration

spanGaps: false cassait la ligne dès qu'un mois de l'agrégation mensuelle
était vide, donnant l'impression de points isolés même sur stations riches.
Le plugin gapShader continue d'afficher en fond gris les coupures ≥ 3 mois,
donc les vraies interruptions restent visuellement signalées."
```

---

## Task 2: Scoring module — skeleton with failing tests

**Files:**
- Create: `viseauoise/dashboard/export_station_quality.py`
- Create: `tests/test_station_quality.py`

- [ ] **Step 1: Write failing tests for scoring primitives**

Create `tests/test_station_quality.py`:

```python
"""Tests pour viseauoise.dashboard.export_station_quality."""

from datetime import datetime

import pytest

from viseauoise.dashboard.export_station_quality import (
    WEIGHTS,
    score_volume,
    score_coverage,
    score_recency,
    score_regularity,
    score_depth,
    composite_score,
    grade_from_score,
    stars_from_score,
    color_from_score,
)


class TestWeights:
    def test_weights_sum_to_one(self):
        assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9

    def test_weights_keys(self):
        assert set(WEIGHTS) == {"volume", "coverage", "recency", "regularity", "depth"}


class TestScoreVolume:
    @pytest.mark.parametrize("n,expected", [
        (0, 0), (50, 0), (99, 0),
        (100, 25), (300, 25), (499, 25),
        (500, 50), (1999, 50),
        (2000, 75), (4999, 75),
        (5000, 100), (10000, 100),
    ])
    def test_volume_boundaries(self, n, expected):
        assert score_volume(n) == expected
```

- [ ] **Step 2: Run tests to verify failure**

Run: `cd C:/VisEauOise && pytest tests/test_station_quality.py -v`
Expected: `ModuleNotFoundError: No module named 'viseauoise.dashboard.export_station_quality'`

- [ ] **Step 3: Create module skeleton with constants only**

Create `viseauoise/dashboard/export_station_quality.py`:

```python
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
    raise NotImplementedError


def score_coverage(n_params: int) -> int:
    """0-100 a partir du nb de parametres distincts parmi les 32 officiels."""
    raise NotImplementedError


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
```

- [ ] **Step 4: Also create `viseauoise/dashboard/__init__.py` if not already present**

Verify with: `ls C:/VisEauOise/viseauoise/dashboard/__init__.py`
If missing, create it empty: `touch C:/VisEauOise/viseauoise/dashboard/__init__.py`
(It already exists per project scan, this step is a no-op safeguard.)

- [ ] **Step 5: Run tests to verify they now import but still fail**

Run: `cd C:/VisEauOise && pytest tests/test_station_quality.py -v`
Expected: import succeeds, `test_weights_sum_to_one` and `test_weights_keys` PASS, volume parametrized tests FAIL with `NotImplementedError`.

- [ ] **Step 6: Commit skeleton**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): skeleton module export_station_quality + tests WEIGHTS"
```

---

## Task 3: Volume + Coverage scoring functions

**Files:**
- Modify: `viseauoise/dashboard/export_station_quality.py` (implement 2 functions)
- Modify: `tests/test_station_quality.py` (add Coverage tests)

- [ ] **Step 1: Add Coverage test class to `tests/test_station_quality.py`**

Append to the test file:

```python
class TestScoreCoverage:
    @pytest.mark.parametrize("n,expected", [
        (0, 0), (3, 0), (4, 0),
        (5, 30), (7, 30), (9, 30),
        (10, 60), (15, 60), (19, 60),
        (20, 85), (25, 85), (29, 85),
        (30, 100), (32, 100),
    ])
    def test_coverage_boundaries(self, n, expected):
        assert score_coverage(n) == expected
```

- [ ] **Step 2: Run tests — both volume and coverage should fail**

Run: `pytest tests/test_station_quality.py -v`
Expected: `NotImplementedError` on volume + coverage tests.

- [ ] **Step 3: Implement `score_volume` and `score_coverage`**

In `viseauoise/dashboard/export_station_quality.py`, replace the two `raise NotImplementedError` bodies:

```python
def score_volume(n: int) -> int:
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
    if n_params < 5:
        return 0
    if n_params < 10:
        return 30
    if n_params < 20:
        return 60
    if n_params < 30:
        return 85
    return 100
```

- [ ] **Step 4: Run tests — both volume and coverage should pass**

Run: `pytest tests/test_station_quality.py -v`
Expected: all volume + coverage parametrized cases PASS.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): criteres Volume + Couverture parametres"
```

---

## Task 4: Recency + Regularity + Depth scoring functions

**Files:**
- Modify: `viseauoise/dashboard/export_station_quality.py`
- Modify: `tests/test_station_quality.py`

- [ ] **Step 1: Add tests for the three remaining criteria**

Append to `tests/test_station_quality.py`:

```python
class TestScoreRecency:
    def _days_ago(self, days):
        return datetime(2026, 4, 21) - _td(days)

    @pytest.mark.parametrize("days_ago,expected", [
        (0, 100), (30, 100), (179, 100),
        (180, 90), (300, 90), (364, 90),
        (365, 70), (500, 70), (729, 70),
        (730, 40), (1500, 40), (1824, 40),
        (1825, 0), (3650, 0),
    ])
    def test_recency_boundaries(self, days_ago, expected):
        today = datetime(2026, 4, 21)
        last = today - _td(days_ago)
        assert score_recency(last, today) == expected

    def test_recency_none_returns_zero(self):
        assert score_recency(None, datetime(2026, 4, 21)) == 0


class TestScoreRegularity:
    @pytest.mark.parametrize("active,total,expected", [
        (0, 10, 0),
        (1, 10, 0),    # 10%
        (2, 10, 40),   # 20%
        (3, 10, 40),   # 30%
        (4, 10, 70),   # 40%
        (5, 10, 70),   # 50%
        (6, 10, 100),  # 60%
        (10, 10, 100),
    ])
    def test_regularity_boundaries(self, active, total, expected):
        assert score_regularity(active, total) == expected

    def test_regularity_zero_total(self):
        assert score_regularity(0, 0) == 0


class TestScoreDepth:
    @pytest.mark.parametrize("years,expected", [
        (0, 0), (0.5, 0), (0.99, 0),
        (1, 30), (2, 30), (2.99, 30),
        (3, 70), (5, 70), (9.99, 70),
        (10, 100), (20, 100),
    ])
    def test_depth_boundaries(self, years, expected):
        assert score_depth(years) == expected
```

And add at the top of the file, near the imports:
```python
from datetime import datetime, timedelta as _td
```

- [ ] **Step 2: Run tests — the 3 new classes should fail with NotImplementedError**

Run: `pytest tests/test_station_quality.py -v`
Expected: recency, regularity, depth tests FAIL.

- [ ] **Step 3: Implement the three functions**

In `viseauoise/dashboard/export_station_quality.py`, add `from datetime import datetime, timedelta` at the top if not already imported, then replace the three function bodies:

```python
def score_recency(last_date, today):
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
    if years < 1:
        return 0
    if years < 3:
        return 30
    if years < 10:
        return 70
    return 100
```

- [ ] **Step 4: Run tests — all 5 criteria scoring tests should pass**

Run: `pytest tests/test_station_quality.py -v`
Expected: all tests PASS.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): criteres Recence + Regularite + Profondeur"
```

---

## Task 5: Composite score + Grade/Stars/Color mapping

**Files:**
- Modify: `viseauoise/dashboard/export_station_quality.py`
- Modify: `tests/test_station_quality.py`

- [ ] **Step 1: Add tests for composite + mapping functions**

Append to `tests/test_station_quality.py`:

```python
class TestCompositeScore:
    def test_all_max(self):
        scores = {"volume": 100, "coverage": 100, "recency": 100,
                  "regularity": 100, "depth": 100}
        assert composite_score(scores, volume_value=10000) == 100

    def test_all_zero(self):
        scores = {"volume": 0, "coverage": 0, "recency": 0,
                  "regularity": 0, "depth": 0}
        assert composite_score(scores, volume_value=0) == 0

    def test_weighted_average(self):
        # 0.25*100 + 0.25*60 + 0.20*70 + 0.20*70 + 0.10*30 = 25+15+14+14+3 = 71
        scores = {"volume": 100, "coverage": 60, "recency": 70,
                  "regularity": 70, "depth": 30}
        assert composite_score(scores, volume_value=6000) == 71

    def test_volume_cap_applies_below_10_measurements(self):
        # Avec peu de mesures, regularite peut etre artificiellement 100.
        # On force le composite a ne pas depasser 19 (grade E).
        scores = {"volume": 0, "coverage": 0, "recency": 100,
                  "regularity": 100, "depth": 100}
        assert composite_score(scores, volume_value=5) == 19

    def test_volume_cap_not_applied_at_exactly_10(self):
        scores = {"volume": 0, "coverage": 100, "recency": 100,
                  "regularity": 100, "depth": 100}
        # Sans cap : 0*0.25 + 100*0.75 = 75
        assert composite_score(scores, volume_value=10) == 75


class TestGrade:
    @pytest.mark.parametrize("s,expected", [
        (0, "E"), (19, "E"),
        (20, "D"), (39, "D"),
        (40, "C"), (59, "C"),
        (60, "B"), (79, "B"),
        (80, "A"), (100, "A"),
    ])
    def test_grade_boundaries(self, s, expected):
        assert grade_from_score(s) == expected


class TestStars:
    @pytest.mark.parametrize("s,expected", [
        (0, 0),
        (1, 1), (19, 1),
        (20, 2), (39, 2),
        (40, 3), (59, 3),
        (60, 4), (79, 4),
        (80, 5), (100, 5),
    ])
    def test_stars_boundaries(self, s, expected):
        assert stars_from_score(s) == expected


class TestColor:
    @pytest.mark.parametrize("s,expected", [
        (0, "red"), (19, "red"),
        (20, "red-light"), (39, "red-light"),
        (40, "orange"), (59, "orange"),
        (60, "green"), (79, "green"),
        (80, "green-dark"), (100, "green-dark"),
    ])
    def test_color_boundaries(self, s, expected):
        assert color_from_score(s) == expected
```

- [ ] **Step 2: Run tests — composite and mapping tests should fail**

Run: `pytest tests/test_station_quality.py -v`
Expected: NotImplementedError on composite, grade, stars, color tests.

- [ ] **Step 3: Implement composite + mappings**

In `viseauoise/dashboard/export_station_quality.py`, replace the 4 remaining function bodies:

```python
def composite_score(criteria_scores: dict, volume_value: int) -> int:
    raw = sum(WEIGHTS[k] * criteria_scores[k] for k in WEIGHTS)
    result = round(raw)
    if volume_value < 10:
        return min(result, 19)
    return result


def grade_from_score(score: int) -> str:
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
    if score >= 80:
        return "green-dark"
    if score >= 60:
        return "green"
    if score >= 40:
        return "orange"
    if score >= 20:
        return "red-light"
    return "red"
```

- [ ] **Step 4: Run tests — all scoring + mapping tests should pass**

Run: `pytest tests/test_station_quality.py -v`
Expected: all tests PASS.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): composite score + mapping grade/stars/color"
```

---

## Task 6: Per-station aggregation + main() JSON export

**Files:**
- Modify: `viseauoise/dashboard/export_station_quality.py` (add `compute_station_quality`, `main`)
- Modify: `tests/test_station_quality.py` (integration tests with synthetic DataFrames)

- [ ] **Step 1: Add integration tests**

Append to `tests/test_station_quality.py`:

```python
import pandas as pd

from viseauoise.dashboard.export_station_quality import compute_station_quality


# Liste des 32 parametres officiels, pour les tests d'integration.
OFFICIAL_PARAMS = {
    "Nitrates", "Orthophosphates", "Ammonium", "DBO5", "DCO",
    "Temperature_eau", "pH", "Conductivite", "Oxygene_dissous", "MES",
    "Turbidite", "Phosphore_total", "Azote_Kjeldahl", "Saturation_O2",
    "Carbone_organique", "Chlorures", "Sulfates", "Plomb", "Cadmium",
    "Cuivre", "Zinc", "Chrome", "Nickel", "Mercure", "Arsenic",
    "Atrazine", "Glyphosate", "Diuron", "Metolachlore", "AMPA",
    "Isoproturon", "Chlortoluron",
}


def _make_df(rows):
    """Construit un master_table minimal. `rows` = liste de (date_str, param)."""
    return pd.DataFrame({
        "date_prelevement": [r[0] for r in rows],
        "label_param": [r[1] for r in rows],
    })


class TestComputeStationQuality:
    def test_rich_station_grade_a(self):
        # 6000 mesures reparties sur 30 params sur 15 ans, mesure recente.
        today = datetime(2026, 4, 21)
        rows = []
        # 200 mesures/an pendant 15 ans sur 30 params
        for year in range(2011, 2026):
            for month in range(1, 13):
                for p in list(OFFICIAL_PARAMS)[:30]:
                    rows.append((f"{year}-{month:02d}-15", p))
        # Une mesure dans la derniere semaine pour la recence
        rows.append(("2026-04-15", "Nitrates"))
        df = _make_df(rows)
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["grade"] == "A"
        assert result["score"] >= 85
        assert result["stars"] == 5

    def test_poor_station_grade_e(self):
        # 5 mesures sur 1 mois en 2008
        today = datetime(2026, 4, 21)
        rows = [(f"2008-03-{d:02d}", "Nitrates") for d in range(1, 6)]
        df = _make_df(rows)
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["grade"] == "E"
        assert result["score"] <= 19
        assert result["criteria"]["volume"]["value"] == 5

    def test_empty_station_no_crash(self):
        today = datetime(2026, 4, 21)
        df = _make_df([])
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["score"] == 0
        assert result["grade"] == "E"
        assert result["stars"] == 0

    def test_unknown_params_ignored_in_coverage(self):
        today = datetime(2026, 4, 21)
        rows = [("2025-01-15", "Nitrates"), ("2025-02-15", "Param_Inconnu_X")]
        df = _make_df(rows)
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["criteria"]["coverage"]["value"] == 1  # uniquement Nitrates compte

    def test_invalid_dates_excluded(self):
        today = datetime(2026, 4, 21)
        rows = [
            ("2025-06-15", "Nitrates"),
            ("", "Nitrates"),
            ("not-a-date", "Nitrates"),
        ]
        df = _make_df(rows)
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        # 3 mesures au total (Volume), mais recence calculee uniquement sur les dates valides
        assert result["criteria"]["volume"]["value"] == 3
        assert result["criteria"]["recency"]["value"] == "2025-06"
```

- [ ] **Step 2: Run tests — integration tests should fail (function not defined)**

Run: `pytest tests/test_station_quality.py -v`
Expected: `ImportError` for `compute_station_quality`.

- [ ] **Step 3: Implement `compute_station_quality`**

Add to `viseauoise/dashboard/export_station_quality.py` (after the mapping functions):

```python
import pandas as pd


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
                "label": _recency_label(rec_s),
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
```

- [ ] **Step 4: Run tests — all compute_station_quality tests should pass**

Run: `pytest tests/test_station_quality.py -v`
Expected: all tests PASS.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): compute_station_quality agregation par station"
```

---

## Task 7: `main()` — read CSV, iterate stations, write JSON

**Files:**
- Modify: `viseauoise/dashboard/export_station_quality.py` (add `main()`)
- Modify: `tests/test_station_quality.py` (test main via tmp_path)

- [ ] **Step 1: Add a test for main() using tmp_path**

Append to `tests/test_station_quality.py`:

```python
import json
from pathlib import Path


class TestMain:
    def test_main_writes_valid_json(self, tmp_path, monkeypatch):
        # CSV minimal
        csv_path = tmp_path / "master.csv"
        pd.DataFrame({
            "code_station": ["A", "A", "B"],
            "date_prelevement": ["2025-01-15", "2025-02-15", "2008-03-10"],
            "label_param": ["Nitrates", "pH", "Nitrates"],
        }).to_csv(csv_path, index=False)

        out_path = tmp_path / "station_quality.json"

        from viseauoise.dashboard.export_station_quality import main

        main(
            master_csv_path=str(csv_path),
            output_path=str(out_path),
            official_params=OFFICIAL_PARAMS,
            today=datetime(2026, 4, 21),
        )

        assert out_path.exists()
        data = json.loads(out_path.read_text(encoding="utf-8"))
        assert set(data["stations"]) == {"A", "B"}
        assert data["weights"] == {
            "volume": 0.25, "coverage": 0.25, "recency": 0.20,
            "regularity": 0.20, "depth": 0.10,
        }
        assert "generated_at" in data
        # Station A (2 mesures 2025) plus recente que B (1 mesure 2008)
        assert data["stations"]["A"]["criteria"]["recency"]["score"] >= \
               data["stations"]["B"]["criteria"]["recency"]["score"]
```

- [ ] **Step 2: Run tests — main test should fail (ImportError)**

Run: `pytest tests/test_station_quality.py::TestMain -v`
Expected: `ImportError`.

- [ ] **Step 3: Implement `main()`**

Add to `viseauoise/dashboard/export_station_quality.py`:

```python
import json

from viseauoise.config import load_config, resolve_path, get_params_cibles, setup_logging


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
```

Also add at the top of the file, near the existing imports:
```python
from pathlib import Path
```

- [ ] **Step 4: Run tests — main test should pass**

Run: `pytest tests/test_station_quality.py -v`
Expected: all tests PASS (grand total: weights + 5 criteria + composite + grade/stars/color + compute + main = ~40+ cases).

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add viseauoise/dashboard/export_station_quality.py tests/test_station_quality.py && git commit -m "feat(quality): main() lit master_table et ecrit station_quality.json"
```

---

## Task 8: Entry-point script + pipeline doc

**Files:**
- Create: `scripts/09_export_station_quality.py`
- Modify: `README.md`

- [ ] **Step 1: Create thin entry point**

Create `scripts/09_export_station_quality.py`:

```python
"""
Entry point: export de la qualite par station vers dashboard/station_quality.json.
Logique dans viseauoise.dashboard.export_station_quality.

Genere un indicateur 0-100 par station (5 criteres) consomme par analyse.html
pour afficher etoiles / stat-card Fiabilite / classement Parametres.
"""

from viseauoise.dashboard.export_station_quality import main

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the script end-to-end against real data**

Run: `cd C:/VisEauOise && python scripts/09_export_station_quality.py`
Expected:
- Log line "Lecture .../master_table.csv"
- Log line "Ecrit .../dashboard/station_quality.json (N stations)" with N around 150-250.
- `dashboard/station_quality.json` created and human-readable.

- [ ] **Step 3: Sanity check the output JSON**

Run: `python -c "import json; d=json.load(open('dashboard/station_quality.json', encoding='utf-8')); print('stations:', len(d['stations'])); sample=next(iter(d['stations'].values())); print('sample:', sample)"`
Expected: prints station count and a sample dict with `score`, `grade`, `stars`, `color`, `criteria`.

- [ ] **Step 4: Update README**

In `C:/VisEauOise/README.md`, in the "Pipeline d'execution" section, after the block `# 6. Corriger les valeurs manquantes` and before `# 7. (Optionnel) Contexte SIG`:

Find:
```bash
# 6. Corriger les valeurs manquantes
python scripts/04b_corriger_master.py

# 7. (Optionnel) Contexte SIG dans ArcGIS Pro
```

Insert after step 6 (before step 7):
```bash
# 6bis. Exporter l'indicateur de fiabilite par station (pour le dashboard)
python scripts/09_export_station_quality.py
```

Also renumber existing steps 7-10 if needed, but inserting a `6bis` keeps numbering stable.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add scripts/09_export_station_quality.py dashboard/station_quality.json README.md && git commit -m "feat(quality): script d'entree 09_export_station_quality + doc pipeline

Ajoute une etape 6bis dans README pour generer dashboard/station_quality.json
apres la correction du master."
```

---

## Task 9: Dashboard — load `station_quality.json`

**Files:**
- Modify: `dashboard/analyse.html` (function `loadConfig`, around line 596)

- [ ] **Step 1: Add `QUALITY` global**

In `dashboard/analyse.html`, locate line 594 which currently reads:
```js
let PARAM_INFO={}, SEUILS_U={}, MODEL_CFG={}, MODEL_ORDER=[];
```

Replace with:
```js
let PARAM_INFO={}, SEUILS_U={}, MODEL_CFG={}, MODEL_ORDER=[];
let QUALITY = {stations: {}};
```

- [ ] **Step 2: Replace `loadConfig()` body (lines 596–621)**

Current code (lines 596–621):
```js
async function loadConfig(){
  const response=await fetch('./config.json',{cache:'no-store'});
  if(!response.ok) throw new Error('config.json introuvable — lancer scripts/08_export_dashboard_config.py');
  const cfg=await response.json();

  MODEL_ORDER=cfg.modeles.ordre.slice();
  Object.entries(cfg.modeles.items).forEach(([name,m])=>{
    MODEL_CFG[name]={color:m.couleur,label:m.label};
  });

  const CLASSES_ORDER=cfg.classes.ordre;
  Object.entries(cfg.parametres).forEach(([key,p])=>{
    SEUILS_U[key]=p.unite;
    PARAM_INFO[key]={
      icon:p.icon,color:p.couleur,unit:p.unite,
      tagline:p.tagline,description:p.description,
      seuils:CLASSES_ORDER.map(c=>({
        label:c,
        range:(p.ranges[c]&&p.ranges[c].range)||'',
        color:(p.ranges[c]&&p.ranges[c].couleur)||cfg.classes.items[c].couleur,
      })),
      impacts:p.impacts,
    };
  });
  SEUILS_U.temp_moy_c='°C';
}
```

Replace with (note: only the fetch step + final QUALITY block are new; the `cfg` parsing logic is identical):
```js
async function loadConfig(){
  const [cfgRes, qualRes] = await Promise.all([
    fetch('./config.json', {cache: 'no-store'}),
    fetch('./station_quality.json', {cache: 'no-store'}).catch(() => null),
  ]);
  if(!cfgRes.ok) throw new Error('config.json introuvable — lancer scripts/08_export_dashboard_config.py');
  const cfg = await cfgRes.json();

  MODEL_ORDER=cfg.modeles.ordre.slice();
  Object.entries(cfg.modeles.items).forEach(([name,m])=>{
    MODEL_CFG[name]={color:m.couleur,label:m.label};
  });

  const CLASSES_ORDER=cfg.classes.ordre;
  Object.entries(cfg.parametres).forEach(([key,p])=>{
    SEUILS_U[key]=p.unite;
    PARAM_INFO[key]={
      icon:p.icon,color:p.couleur,unit:p.unite,
      tagline:p.tagline,description:p.description,
      seuils:CLASSES_ORDER.map(c=>({
        label:c,
        range:(p.ranges[c]&&p.ranges[c].range)||'',
        color:(p.ranges[c]&&p.ranges[c].couleur)||cfg.classes.items[c].couleur,
      })),
      impacts:p.impacts,
    };
  });
  SEUILS_U.temp_moy_c='°C';

  if (qualRes && qualRes.ok) {
    QUALITY = await qualRes.json();
  } else {
    console.warn('[quality] station_quality.json non disponible — lancer scripts/09_export_station_quality.py');
  }
  window.QUALITY = QUALITY;
}
```

- [ ] **Step 4: Manual verification**

Run: `cd C:/VisEauOise && python -m http.server 8000`
Open: `http://localhost:8000/dashboard/analyse.html`
Open devtools console.
Expected:
- No error in console.
- Run `QUALITY.stations` in console → returns an object with ~200 station codes as keys.
- Run `Object.keys(QUALITY.stations).length` → ~150-250.

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add dashboard/analyse.html && git commit -m "feat(dashboard): chargement de station_quality.json en parallele de config.json"
```

---

## Task 10: Dashboard — étoiles dans les 5 `<select>` Station

**Files:**
- Modify: `dashboard/analyse.html` (function `populateSelect`, around line 740)

- [ ] **Step 1: Locate `populateSelect` (inside `buildAllSelectors`)**

Find this block (around line 740):
```js
function populateSelect(sel){
  sel.innerHTML='';
  groupKeys.forEach(gk=>{
    const og=document.createElement('optgroup');og.label=gk;
    groups.get(gk).forEach(s=>{
      const o=document.createElement('option');o.value=s.code;
      o.textContent=`${s.nom}${s.commune?' ('+s.commune+')':''}`;
      og.appendChild(o);
    });
    sel.appendChild(og);
  });
}
```

- [ ] **Step 2: Add helper `qualityPrefix(code)` just above `populateSelect`**

Insert before `populateSelect`:
```js
function qualityPrefix(code){
  const q = QUALITY?.stations?.[code];
  if(!q || !Number.isInteger(q.stars)) return '';
  const filled = '★'.repeat(q.stars);
  const empty = '☆'.repeat(5 - q.stars);
  return filled + empty + ' ';
}
function qualityScoreOf(code){
  return QUALITY?.stations?.[code]?.score ?? -1;
}
```

- [ ] **Step 3: Update `populateSelect` to sort by score and prefix with stars**

Replace the inner `groups.get(gk).forEach(...)` loop with a sorted copy + star prefix:
```js
function populateSelect(sel){
  sel.innerHTML='';
  groupKeys.forEach(gk=>{
    const og=document.createElement('optgroup');og.label=gk;
    const sorted = [...groups.get(gk)].sort((a,b) => {
      const sa = qualityScoreOf(a.code), sb = qualityScoreOf(b.code);
      if (sb !== sa) return sb - sa;
      return a.nom.localeCompare(b.nom);
    });
    sorted.forEach(s=>{
      const o=document.createElement('option');o.value=s.code;
      o.textContent=`${qualityPrefix(s.code)}${s.nom}${s.commune?' ('+s.commune+')':''}`;
      og.appendChild(o);
    });
    sel.appendChild(og);
  });
}
```

- [ ] **Step 4: Remove the now-unused `window.QUALITY = QUALITY` from Task 9**

(Already in `loadConfig`; this is just a check — no action needed if Task 9 was applied correctly.)

- [ ] **Step 5: Manual verification**

Reload `http://localhost:8000/dashboard/analyse.html`.
Expected:
- Each of the 5 station `<select>`s (Exploration, Comparaison, Correlations, Predictions, nav-bar) shows stations prefixed with `★★★★★ Name (Commune)`, sorted by score descending within each `optgroup`.
- If a station has no quality entry, no prefix is added, and it appears at the bottom of its group.

- [ ] **Step 6: Commit**

```bash
cd C:/VisEauOise && git add dashboard/analyse.html && git commit -m "feat(dashboard): etoiles de fiabilite dans les selects Station

Les 5 selects synchronises (selStation / compStation / corrStation /
predStation / navStation) prefixent chaque option avec ★★★★☆ et trient
par score decroissant a l'interieur de chaque optgroup cours d'eau."
```

---

## Task 11: Dashboard — stat-card Fiabilité dans Exploration

**Files:**
- Modify: `dashboard/analyse.html` (HTML `statsRow` around line 436, CSS, function `updateStats` around line 846)

- [ ] **Step 1: Add CSS for `.quality-card`**

Find the existing CSS block (search for `.stat-card {`). Inside the main `<style>` tag, add at the end of the CSS:

```css
.quality-card { position: relative; }
.quality-card .stars { font-size: 1.1rem; letter-spacing: 2px; }
.quality-card .percent { font-size: 1rem; font-weight: 600; margin-left: 6px; color: var(--text2); }
.quality-card .quality-grade { font-size: .68rem; font-weight: 600; text-transform: uppercase; margin-top: 2px; }
.quality-card details { margin-top: 6px; font-size: .7rem; color: var(--text2); }
.quality-card details summary { cursor: pointer; color: var(--text3); }
.quality-card details ul { margin: 4px 0 0; padding-left: 18px; line-height: 1.5; }
.quality-color-green-dark { color: #1E8E3E; }
.quality-color-green      { color: #34A853; }
.quality-color-orange     { color: #F9AB00; }
.quality-color-red-light  { color: #EA8600; }
.quality-color-red        { color: #D93025; }
```

- [ ] **Step 2: Update `statsRow` HTML to add the Fiabilité card**

Find (around line 436):
```html
<div class="stats-row" id="statsRow">
  <div class="stat-card"><div class="s-label">Minimum</div><div class="s-value">—</div></div>
  ...
</div>
```

Replace with:
```html
<div class="stats-row" id="statsRow">
  <div class="stat-card quality-card" id="qualityCard"><div class="s-label">Fiabilité</div><div class="s-value">—</div></div>
  <div class="stat-card"><div class="s-label">Minimum</div><div class="s-value">—</div></div>
  <div class="stat-card"><div class="s-label">Maximum</div><div class="s-value">—</div></div>
  <div class="stat-card"><div class="s-label">Moyenne</div><div class="s-value">—</div></div>
  <div class="stat-card"><div class="s-label">Mesures</div><div class="s-value">—</div></div>
</div>
```

- [ ] **Step 3: Update `updateStats()` to render the quality card**

Locate `updateStats(code, param, pp)` (around line 846). Every branch currently overwrites `statsRow.innerHTML` entirely with the 4 basic cards. Instead, split responsibility:

Add a helper just above `updateStats`:
```js
function renderQualityCard(code){
  const el = document.getElementById('qualityCard');
  if(!el) return;
  const q = QUALITY?.stations?.[code];
  if(!q){
    el.innerHTML = '<div class="s-label">Fiabilité</div><div class="s-value">—</div>';
    return;
  }
  const stars = '★'.repeat(q.stars) + '☆'.repeat(5 - q.stars);
  const colorClass = 'quality-color-' + q.color;
  const c = q.criteria;
  el.innerHTML = `
    <div class="s-label">Fiabilité</div>
    <div class="s-value">
      <span class="stars ${colorClass}">${stars}</span>
      <span class="percent">${q.score}%</span>
    </div>
    <div class="quality-grade ${colorClass}">Grade ${q.grade}</div>
    <details>
      <summary>Détails des critères</summary>
      <ul>
        <li>Volume : ${c.volume.label} (${c.volume.score}/100)</li>
        <li>Couverture : ${c.coverage.label} (${c.coverage.score}/100)</li>
        <li>Récence : ${c.recency.label} (${c.recency.score}/100)</li>
        <li>Régularité : ${c.regularity.label} (${c.regularity.score}/100)</li>
        <li>Historique : ${c.depth.label} (${c.depth.score}/100)</li>
      </ul>
    </details>`;
}
```

Then modify every `document.getElementById('statsRow').innerHTML = ...` inside `updateStats` so that it now targets **only the 4 last cards** by wrapping them in a helper. Replace the body of `updateStats` with:

```js
function updateStats(code, param, pp){
  renderQualityCard(code);
  const u = SEUILS_U[param] || '';
  const baseCards = (cards) => {
    const q = document.getElementById('qualityCard')?.outerHTML || '';
    document.getElementById('statsRow').innerHTML = q + cards;
  };

  if(pp?.stats){
    const s = pp.stats;
    baseCards(`
      <div class="stat-card"><div class="s-label">Minimum</div><div class="s-value">${s.min}<span class="s-unit">${u}</span></div></div>
      <div class="stat-card"><div class="s-label">Maximum</div><div class="s-value">${s.max}<span class="s-unit">${u}</span></div></div>
      <div class="stat-card"><div class="s-label">Moyenne</div><div class="s-value">${s.moy}<span class="s-unit">${u}</span></div></div>
      <div class="stat-card"><div class="s-label">Mesures</div><div class="s-value">${s.n}</div></div>`);
    return;
  }
  const vals = DATA.filter(r => String(r.code_station) == code && r.label_param === param)
    .map(r => +r.resultat).filter(v => !isNaN(v));
  if(param === 'temp_moy_c'){
    const tv = DATA.filter(r => String(r.code_station) == code && r.temp_moy_c !== '' && !isNaN(+r.temp_moy_c))
      .map(r => +r.temp_moy_c);
    if(tv.length){
      const mn = Math.min(...tv), mx = Math.max(...tv), mo = tv.reduce((a,b) => a+b, 0)/tv.length;
      baseCards(`<div class="stat-card"><div class="s-label">Minimum</div><div class="s-value">${mn.toFixed(1)}<span class="s-unit">°C</span></div></div><div class="stat-card"><div class="s-label">Maximum</div><div class="s-value">${mx.toFixed(1)}<span class="s-unit">°C</span></div></div><div class="stat-card"><div class="s-label">Moyenne</div><div class="s-value">${mo.toFixed(1)}<span class="s-unit">°C</span></div></div><div class="stat-card"><div class="s-label">Mesures</div><div class="s-value">${tv.length}</div></div>`);
      return;
    }
  }
  if(vals.length){
    const mn = Math.min(...vals), mx = Math.max(...vals), mo = vals.reduce((a,b) => a+b, 0)/vals.length;
    baseCards(`<div class="stat-card"><div class="s-label">Minimum</div><div class="s-value">${mn.toFixed(2)}<span class="s-unit">${u}</span></div></div><div class="stat-card"><div class="s-label">Maximum</div><div class="s-value">${mx.toFixed(2)}<span class="s-unit">${u}</span></div></div><div class="stat-card"><div class="s-label">Moyenne</div><div class="s-value">${mo.toFixed(2)}<span class="s-unit">${u}</span></div></div><div class="stat-card"><div class="s-label">Mesures</div><div class="s-value">${vals.length}</div></div>`);
  } else {
    baseCards('<div class="stat-card"><div class="s-label">—</div><div class="s-value">—</div></div>'.repeat(4));
  }
}
```

Note: the `baseCards` helper re-inserts the current `qualityCard` before the 4 metric cards every time, so the quality card is not overwritten.

- [ ] **Step 4: Manual verification**

Reload the dashboard, Exploration tab.
Expected:
- 5 cards visible in the stats row: `Fiabilité ★★★★☆ 82% Grade A` first, then Min/Max/Moyenne/Mesures.
- Clicking `Détails des critères` expands a list of 5 criteria with label + sub-score.
- Changing station refreshes the Fiabilité card.
- Changing parameter does NOT change the Fiabilité card (it's station-level).

- [ ] **Step 5: Commit**

```bash
cd C:/VisEauOise && git add dashboard/analyse.html && git commit -m "feat(dashboard): stat-card Fiabilite dans Exploration

Ajoute une 5e carte avant Min/Max/Moyenne/Mesures, affichant
etoiles + score % + grade + details depliables des 5 criteres."
```

---

## Task 12: Dashboard — refonte du classement onglet "Paramètres"

**Files:**
- Modify: `dashboard/analyse.html` (HTML block around line 495-497, JS rendering function)

- [ ] **Step 1: Locate the existing ranking block**

Find (around line 495):
```html
<div class="card" style="margin-bottom:18px">
  <div class="card-title">🏆 Classement des stations par nombre de paramètres mesurés</div>
  <div style="font-size:.82rem;color:var(--text2);margin-bottom:12px">Ce classement identifie les stations les mieux suivies (plus de paramètres = meilleure couverture analytique).</div>
  <div id="stationRanking" style="max-height:400px;overflow-y:auto"></div>
</div>
```

Also locate the JS function that populates `stationRanking` (search for `stationRanking` in the JS code).

- [ ] **Step 2: Update HTML — title + search field**

Replace the block above with:
```html
<div class="card" style="margin-bottom:18px">
  <div class="card-title">🏆 Classement des stations par indice de fiabilité</div>
  <div style="font-size:.82rem;color:var(--text2);margin-bottom:12px">Score composite 0–100 basé sur 5 critères : volume de mesures, couverture des 32 paramètres, récence, régularité temporelle et profondeur historique.</div>
  <input type="search" id="stationRankingSearch" placeholder="🔍 Rechercher une station…" style="width:100%;padding:8px 12px;margin-bottom:12px;border:1px solid var(--border,#ddd);border-radius:8px;font-size:.85rem">
  <div id="stationRanking" style="max-height:520px;overflow-y:auto"></div>
</div>
```

- [ ] **Step 3: Replace the JS rendering function**

The existing function is `buildStationRanking()` at lines 1063-1099 of `dashboard/analyse.html`. It is called from `buildParamCards()` at line 1101. Replace the **entire** `buildStationRanking` function body (lines 1063-1099) with:

```js
function buildStationRanking(filter=''){
  const host = document.getElementById('stationRanking');
  if(!host) return;
  const stations = window.__stations || [];
  const q = (filter || '').trim().toLowerCase();
  const rows = stations
    .filter(s => !q || (s.nom || '').toLowerCase().includes(q) || (s.commune || '').toLowerCase().includes(q))
    .map(s => {
      const qd = QUALITY?.stations?.[s.code];
      return { ...s, qd };
    })
    .sort((a,b) => (b.qd?.score ?? -1) - (a.qd?.score ?? -1));

  if(rows.length === 0){ host.innerHTML = '<div class="no-data">Aucune station</div>'; return; }

  const rowsHtml = rows.map((s, i) => {
    const qd = s.qd;
    if(!qd){
      return `<tr class="rk-no-data"><td>${i+1}</td><td>${s.nom}</td><td colspan="6" style="color:var(--text3);font-style:italic">Indice non disponible</td></tr>`;
    }
    const stars = '★'.repeat(qd.stars) + '☆'.repeat(5 - qd.stars);
    const cc = 'quality-color-' + qd.color;
    const c = qd.criteria;
    return `<tr>
      <td>${i+1}</td>
      <td><a href="#" onclick="setActiveStation('${s.code}');return false">${s.nom}</a></td>
      <td class="${cc}"><span class="stars">${stars}</span> <b>${qd.score}%</b></td>
      <td>${c.volume.value}</td>
      <td>${c.coverage.value}/32</td>
      <td>${c.recency.value}</td>
      <td>${Math.round((c.regularity.value||0)*100)}%</td>
      <td>${c.depth.value} ans</td>
    </tr>`;
  }).join('');

  host.innerHTML = `
    <table class="rk-table" style="width:100%;border-collapse:collapse;font-size:.82rem">
      <thead>
        <tr style="text-align:left;border-bottom:1px solid var(--border,#eee);color:var(--text2)">
          <th style="padding:6px 8px">#</th>
          <th style="padding:6px 8px">Station</th>
          <th style="padding:6px 8px">Note</th>
          <th style="padding:6px 8px">Volume</th>
          <th style="padding:6px 8px">Params</th>
          <th style="padding:6px 8px">Dernière</th>
          <th style="padding:6px 8px">Régularité</th>
          <th style="padding:6px 8px">Historique</th>
        </tr>
      </thead>
      <tbody>${rowsHtml}</tbody>
    </table>`;
}

```

Then, **still inside** `dashboard/analyse.html` but outside `buildStationRanking`, wire the search input. Add this just after the `buildStationRanking` function definition:

```js
// Recherche en temps reel dans le classement Parametres
document.addEventListener('input', (e) => {
  if (e.target && e.target.id === 'stationRankingSearch') {
    buildStationRanking(e.target.value);
  }
});
```

(Event delegation on `document` avoids timing issues with when the search input exists in the DOM.)

The existing call site in `buildParamCards()` (line 1101) already calls `buildStationRanking()` with no argument — keep it unchanged.

- [ ] **Step 4: Minimal table CSS (append to the `<style>` block)**

```css
.rk-table tbody tr { border-bottom: 1px solid rgba(0,0,0,.04); }
.rk-table tbody tr:hover { background: rgba(14,77,100,.03); }
.rk-table td { padding: 6px 8px; }
.rk-table a { color: inherit; text-decoration: none; border-bottom: 1px dashed var(--text3); }
.rk-table a:hover { color: var(--primary); }
```

- [ ] **Step 5: Manual verification**

Reload the dashboard, Paramètres tab.
Expected:
- Title reads "Classement des stations par indice de fiabilité".
- Table shows all stations sorted by score descending.
- Top rows have ★★★★★ and green color.
- Clicking a station name switches to Exploration tab on that station.
- Typing in the search field filters rows in real time.
- Stations with no quality data appear at the bottom with "Indice non disponible".

- [ ] **Step 6: Commit**

```bash
cd C:/VisEauOise && git add dashboard/analyse.html && git commit -m "feat(dashboard): refonte classement Parametres par indice de fiabilite

Remplace le classement par nb de parametres par un tableau triable
avec score composite, recherche par nom et lien vers Exploration."
```

---

## Task 13: Final integration verification

**Files:** none (verification only)

- [ ] **Step 1: Run the full test suite**

Run: `cd C:/VisEauOise && pytest tests/ -v`
Expected: all existing tests still pass + new `test_station_quality.py` tests pass.

- [ ] **Step 2: Regenerate the JSON**

Run: `python scripts/09_export_station_quality.py`
Expected: fresh `dashboard/station_quality.json`.

- [ ] **Step 3: Full browser walkthrough**

Serve: `python -m http.server 8000`
Open: `http://localhost:8000/dashboard/analyse.html`

Check each tab:
- **Exploration** : station select shows stars ; Fiabilité stat-card visible and correct ; série temporelle has continuous line on a data-rich station ; grey zones still visible on sparse stations.
- **Comparaison** : `compStation` select also shows stars and is sorted by score.
- **Paramètres** : new table present, sortable, filterable.
- **Corrélations** : `corrStation` select shows stars.
- **Prédictions IA** : `predStation` select shows stars.
- **Nav-bar Station dropdown** shows stars.

Check devtools console:
- No errors.
- `QUALITY.stations` populated.

- [ ] **Step 4: Remove `station_quality.json` and verify graceful degradation**

Temporarily rename: `mv dashboard/station_quality.json dashboard/station_quality.json.bak`
Reload the dashboard.
Expected:
- Console warning: `[quality] station_quality.json non disponible — lancer scripts/09_export_station_quality.py`
- Selects show stations without stars, alphabetical order within group.
- Exploration stat-card "Fiabilité" shows `—`.
- Paramètres tab shows all stations with "Indice non disponible" in the Note column.
- No JS errors.

Restore: `mv dashboard/station_quality.json.bak dashboard/station_quality.json`

- [ ] **Step 5: Final commit if any fixes were made during verification**

If the walkthrough revealed a small bug, fix it and commit with message `fix(quality): <short description>`.

---

## Definition of Done

- `pytest tests/test_station_quality.py -v` : all green.
- `pytest tests/ -v` : no regression.
- `python scripts/09_export_station_quality.py` runs without error and produces `dashboard/station_quality.json`.
- Browser walkthrough above passes on all 5 tabs.
- Graceful degradation works when the JSON is removed.
- All changes committed in small focused commits.
- README updated with the new pipeline step.
