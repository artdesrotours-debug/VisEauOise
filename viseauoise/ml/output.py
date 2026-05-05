"""
VisEauOise ML — Construction et sauvegarde du payload predictions.json.
"""

import json
from datetime import datetime, timezone

from .config import (
    BACKTEST_FOLDS, FREQUENCE, HORIZON_COURT, HORIZON_LONG, SORTIE, VERSION
)


def build_payload(resultats, meteo_ok, modeles_globaux, use_prophet, use_sarima):
    run_at = datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "meta": {
            "version": VERSION,
            "run_at": run_at,
            "frequence": FREQUENCE,
            "horizon_court": HORIZON_COURT,
            "horizon_long": HORIZON_LONG,
            "backtest_folds": BACKTEST_FOLDS,
            "n_stations": len([v for v in resultats.values() if v["params"]]),
            "meteo_ok": meteo_ok,
            "modeles_globaux": modeles_globaux,
            "modeles_locaux": {
                "Prophet": use_prophet,
                "SARIMA": use_sarima,
            },
            "total_modeles": len(modeles_globaux) + sum([use_prophet, use_sarima]),
        },
        "stations": resultats,
    }


def save_predictions(payload):
    sortie_date = str(SORTIE).replace(".json", f"_{datetime.now().strftime('%Y%m%d')}.json")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    with open(sortie_date, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    return sortie_date
