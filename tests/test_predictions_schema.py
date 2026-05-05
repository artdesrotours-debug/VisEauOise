"""Tests de validation du schema predictions.json."""

import json

import pytest

from viseauoise.config import load_config, resolve_path

PREDICTIONS_PATH = resolve_path(load_config()["paths"]["predictions"])


@pytest.fixture
def predictions():
    if not PREDICTIONS_PATH.exists():
        pytest.skip("predictions.json non genere")
    with open(PREDICTIONS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestPredictionsSchema:
    def test_has_meta(self, predictions):
        assert "meta" in predictions

    def test_has_stations(self, predictions):
        assert "stations" in predictions
        assert len(predictions["stations"]) > 0

    def test_meta_fields(self, predictions):
        meta = predictions["meta"]
        assert "version" in meta
        assert "run_at" in meta
        assert "n_stations" in meta
        assert "modeles_globaux" in meta
        assert "modeles_locaux" in meta
        assert "total_modeles" in meta

    def test_meta_version_6(self, predictions):
        assert predictions["meta"]["version"] == "6.0"

    def test_station_structure(self, predictions):
        for code, station in predictions["stations"].items():
            assert "libelle_station" in station
            assert "params" in station
            if station["params"]:
                break
        else:
            pytest.skip("Aucune station avec predictions")

    def test_param_structure(self, predictions):
        for code, station in predictions["stations"].items():
            for param_name, param_data in station["params"].items():
                assert "historique" in param_data
                assert "meilleur_modele" in param_data
                assert "confiance" in param_data
                assert "predictions" in param_data
                assert "tous_modeles_preds" in param_data
                assert "tous_modeles_mae" in param_data
                assert "stats" in param_data
                return
        pytest.skip("Aucune donnee de parametre trouvee")

    def test_prediction_entry_fields(self, predictions):
        for code, station in predictions["stations"].items():
            for param_name, param_data in station["params"].items():
                for pred in param_data["predictions"]:
                    assert "date" in pred
                    assert "valeur" in pred
                    assert "horizon" in pred
                    assert pred["horizon"] in ("court", "long")
                    assert "qualite" in pred
                    assert pred["valeur"] >= 0
                    return
        pytest.skip("Aucune prediction trouvee")

    def test_multiple_models_present(self, predictions):
        all_models = set()
        for station in predictions["stations"].values():
            for param_data in station["params"].values():
                all_models.update(param_data.get("tous_modeles_preds", {}).keys())
        assert len(all_models) >= 2, f"Seulement {len(all_models)} modele(s) : {all_models}"

    def test_confiance_levels_valid(self, predictions):
        valid = {"haute", "moyenne", "faible", "aucune"}
        for station in predictions["stations"].values():
            for param_data in station["params"].values():
                assert param_data["confiance"] in valid

    def test_stats_completeness(self, predictions):
        for station in predictions["stations"].values():
            for param_data in station["params"].values():
                stats = param_data["stats"]
                assert "min" in stats
                assert "max" in stats
                assert "moy" in stats
                assert "std" in stats
                assert "n" in stats
                assert stats["n"] >= 1
                return
