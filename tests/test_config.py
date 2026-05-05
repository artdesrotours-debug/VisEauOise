"""Tests pour le chargeur de configuration."""

import pytest

from viseauoise.config import load_config, resolve_path, get_params_cibles, get_seuils, PROJECT_ROOT


class TestConfig:
    def test_load_config_returns_dict(self):
        cfg = load_config()
        assert isinstance(cfg, dict)

    def test_config_has_required_sections(self):
        cfg = load_config()
        for section in ["paths", "api", "zone", "temporal", "meteo", "ml", "parametres", "seuils"]:
            assert section in cfg, f"Section manquante : {section}"

    def test_paths_resolve_correctly(self):
        cfg = load_config()
        master = resolve_path(cfg["paths"]["master_table"])
        assert master.is_absolute()
        assert str(master).endswith("master_table.csv")

    def test_project_root_exists(self):
        assert PROJECT_ROOT.exists()
        assert (PROJECT_ROOT / "config.yaml").exists()

    def test_params_cibles_has_32_params(self):
        cfg = load_config()
        params = get_params_cibles(cfg)
        assert len(params) == 32
        assert "1340" in params
        assert params["1340"] == "Nitrates"

    def test_seuils_cover_all_params(self):
        cfg = load_config()
        seuils = get_seuils(cfg)
        params = get_params_cibles(cfg)
        for label in params.values():
            assert label in seuils, f"Seuil manquant pour {label}"

    def test_ml_config_values(self):
        cfg = load_config()
        ml = cfg["ml"]
        assert ml["horizon_court"] == 3
        assert ml["horizon_long"] == 6
        assert ml["backtest_folds"] == 3
        assert ml["min_points_serie"] == 8

    def test_zone_config(self):
        cfg = load_config()
        zone = cfg["zone"]
        assert zone["latitude"] == pytest.approx(49.4295)
        assert zone["longitude"] == pytest.approx(2.0807)
        assert zone["rayon_km"] == 40

    def test_api_urls_are_valid(self):
        cfg = load_config()
        for key, url in cfg["api"].items():
            assert url.startswith("https://"), f"URL invalide pour {key}: {url}"
