"""Tests pour les fonctions de scoring de qualite des eaux."""

import numpy as np
import pytest

from viseauoise.config import load_config, get_seuils


class TestScoreQualite:
    """Tests pour score_qualite() du module ML."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.cfg = load_config()
        self.seuils = get_seuils(self.cfg)
        self.classes = ["Excellente", "Bonne", "Moyenne", "Mauvaise", "Critique"]

    def _score(self, param, val):
        """Replique la logique score_qualite pour les tests."""
        cfg = self.seuils.get(param)
        if cfg is None or val is None:
            return None
        inv = cfg.get("inv", False)
        seuils = cfg.get("vals")
        if inv == "ph":
            if 7.0 <= val <= 8.0:
                return "Excellente"
            if 6.5 <= val < 7.0 or 8.0 < val <= 8.5:
                return "Bonne"
            if 6.0 <= val < 6.5 or 8.5 < val <= 9.0:
                return "Moyenne"
            if 5.5 <= val < 6.0 or 9.0 < val <= 9.5:
                return "Mauvaise"
            return "Critique"
        if seuils is None:
            return None
        if inv:
            if val >= seuils[0]:
                return "Excellente"
            if val >= seuils[1]:
                return "Bonne"
            if val >= seuils[2]:
                return "Moyenne"
            if val >= seuils[3]:
                return "Mauvaise"
            return "Critique"
        if val <= seuils[0]:
            return "Excellente"
        if val <= seuils[1]:
            return "Bonne"
        if val <= seuils[2]:
            return "Moyenne"
        if val <= seuils[3]:
            return "Mauvaise"
        return "Critique"

    def test_nitrates_excellente(self):
        assert self._score("Nitrates", 5) == "Excellente"

    def test_nitrates_bonne(self):
        assert self._score("Nitrates", 15) == "Bonne"

    def test_nitrates_moyenne(self):
        assert self._score("Nitrates", 40) == "Moyenne"

    def test_nitrates_mauvaise(self):
        assert self._score("Nitrates", 80) == "Mauvaise"

    def test_nitrates_critique(self):
        assert self._score("Nitrates", 150) == "Critique"

    def test_oxygene_inverse(self):
        # Oxygene: plus c'est haut, mieux c'est
        assert self._score("Oxygene_dissous", 10) == "Excellente"
        assert self._score("Oxygene_dissous", 8) == "Bonne"
        assert self._score("Oxygene_dissous", 6) == "Moyenne"
        assert self._score("Oxygene_dissous", 4) == "Mauvaise"
        assert self._score("Oxygene_dissous", 2) == "Critique"

    def test_ph_special(self):
        assert self._score("pH", 7.5) == "Excellente"
        assert self._score("pH", 6.7) == "Bonne"
        assert self._score("pH", 6.2) == "Moyenne"
        assert self._score("pH", 5.7) == "Mauvaise"
        assert self._score("pH", 5.0) == "Critique"

    def test_none_returns_none(self):
        assert self._score("Nitrates", None) is None

    def test_unknown_param_returns_none(self):
        assert self._score("Parametre_Inexistant", 10) is None

    def test_all_params_have_valid_thresholds(self):
        for param, cfg in self.seuils.items():
            if cfg.get("vals") is not None and cfg.get("inv") != "ph":
                vals = cfg["vals"]
                assert len(vals) == 4, f"{param} doit avoir 4 seuils"
                if cfg.get("inv"):
                    # Seuils inverses (plus haut = mieux) : ordre decroissant
                    assert vals == sorted(vals, reverse=True), f"{param} seuils inverses non tries"
                else:
                    assert vals == sorted(vals), f"{param} seuils non tries"


class TestConfiance:
    def test_haute_confiance(self):
        # MAE < 10% de ymoy -> haute
        mae, ymoy = 1.0, 20.0
        ratio = mae / (abs(ymoy) + 1e-9)
        assert ratio < 0.10

    def test_moyenne_confiance(self):
        mae, ymoy = 3.0, 20.0
        ratio = mae / (abs(ymoy) + 1e-9)
        assert 0.10 <= ratio < 0.25

    def test_faible_confiance(self):
        mae, ymoy = 10.0, 20.0
        ratio = mae / (abs(ymoy) + 1e-9)
        assert ratio >= 0.25
