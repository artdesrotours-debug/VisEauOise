"""
VisEauOise - Chargeur de configuration centralisee.
Fournit l'acces au config.yaml depuis n'importe quel module du package.
"""

import logging
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


def load_config():
    """Charge et retourne la configuration YAML du projet."""
    if not CONFIG_PATH.exists():
        print(f"ERREUR: config.yaml introuvable : {CONFIG_PATH}")
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve_path(relative_path):
    """Resout un chemin relatif par rapport a la racine du projet."""
    return PROJECT_ROOT / relative_path


def get_params_cibles(cfg):
    """Retourne le dictionnaire code_sandre -> label depuis la config."""
    return {str(k): v for k, v in cfg["parametres"].items()}


def get_seuils(cfg):
    """Retourne les seuils de qualite depuis la config."""
    return cfg.get("seuils", {})


def setup_logging(cfg, name="viseauoise", log_file=None):
    """Configure le logging de maniere coherente pour tous les scripts."""
    log_cfg = cfg.get("logging", {})
    level = getattr(logging, log_cfg.get("level", "INFO").upper(), logging.INFO)
    fmt = log_cfg.get("format", "%(asctime)s [%(levelname)s] %(message)s")
    datefmt = log_cfg.get("datefmt", "%H:%M:%S")

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        formatter = logging.Formatter(fmt, datefmt=datefmt)

        ch = logging.StreamHandler()
        ch.setLevel(level)
        ch.setFormatter(formatter)
        logger.addHandler(ch)

        if log_file:
            log_path = resolve_path(log_file) if not Path(log_file).is_absolute() else Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            fh = logging.FileHandler(log_path, encoding="utf-8")
            fh.setLevel(logging.DEBUG)
            fh.setFormatter(formatter)
            logger.addHandler(fh)

    return logger
