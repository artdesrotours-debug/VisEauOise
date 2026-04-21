"""Tests pour viseauoise.dashboard.export_station_quality."""

from datetime import datetime, timedelta as _td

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

    def test_all_dates_invalid_label_is_coherent(self):
        # Des lignes existent mais aucune date n'est parseable : le label ne doit
        # PAS dire "mesure de plus de 5 ans", sinon il contredit la value.
        today = datetime(2026, 4, 21)
        rows = [("", "Nitrates"), ("not-a-date", "Nitrates")]
        df = _make_df(rows)
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["criteria"]["recency"]["value"] == "Aucune mesure"
        assert result["criteria"]["recency"]["label"] == "Aucune date valide"
        assert result["criteria"]["recency"]["score"] == 0

    def test_empty_station_recency_label_is_coherent(self):
        # Station vide : le label doit etre coherent (pas "> 5 ans").
        today = datetime(2026, 4, 21)
        df = _make_df([])
        result = compute_station_quality(df, today=today, official_params=OFFICIAL_PARAMS)
        assert result["criteria"]["recency"]["label"] == "Aucune date valide"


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

    def test_main_skips_whitespace_and_empty_station_codes(self, tmp_path):
        # Les codes Hubeau peuvent arriver avec des espaces paddes ou vides.
        # main() doit les normaliser et les sauter sans creer de cles fantomes.
        csv_path = tmp_path / "master.csv"
        pd.DataFrame({
            "code_station": ["  A  ", "A", "   ", ""],  # "  A  " == "A" apres strip
            "date_prelevement": ["2025-01-15", "2025-02-15", "2025-03-10", "2025-04-10"],
            "label_param": ["Nitrates", "pH", "Nitrates", "Nitrates"],
        }).to_csv(csv_path, index=False)

        out_path = tmp_path / "station_quality.json"

        from viseauoise.dashboard.export_station_quality import main

        main(
            master_csv_path=str(csv_path),
            output_path=str(out_path),
            official_params=OFFICIAL_PARAMS,
            today=datetime(2026, 4, 21),
        )

        data = json.loads(out_path.read_text(encoding="utf-8"))
        # Seule la station "A" doit etre exportee ; vides et espaces sont ignores.
        assert set(data["stations"]) == {"A"}
        # Les 2 mesures paddees + propres doivent bien etre fusionnees sous "A".
        assert data["stations"]["A"]["criteria"]["volume"]["value"] == 2
