"""
VisEauOise ML — Configuration et constantes globales.
Charge config.yaml une fois et expose les valeurs aux autres modules ml.
"""

from viseauoise.config import (
    load_config, resolve_path, get_params_cibles, get_seuils, setup_logging
)

CFG = load_config()
ML_CFG = CFG["ml"]
PATHS = CFG["paths"]

MASTER = resolve_path(PATHS["master_table"])
METEO_RAW = resolve_path(PATHS["meteo_stations"])
SORTIE = resolve_path(PATHS["predictions"])
LOG_PATH = resolve_path(PATHS["predictions_log"])

VERSION = ML_CFG["version"]
FREQUENCE = ML_CFG["frequence"]
HORIZON_COURT = ML_CFG["horizon_court"]
HORIZON_LONG = ML_CFG["horizon_long"]
BACKTEST_FOLDS = ML_CFG["backtest_folds"]
MIN_POINTS_SERIE = ML_CFG["min_points_serie"]
MIN_POINTS_LOCAL = ML_CFG["min_points_local"]
GLOBAL_MARGIN = ML_CFG["global_margin"]

PARAMS_CIBLES = list(get_params_cibles(CFG).values())
SEUILS = get_seuils(CFG)

log = setup_logging(CFG, name="predictions", log_file=str(LOG_PATH))
