"""
VisEauOise ML — Scoring qualite des eaux.
Classification en 5 classes selon les seuils DCE definis en config.
"""

import numpy as np

from .config import SEUILS

CLASSES = ["Excellente", "Bonne", "Moyenne", "Mauvaise", "Critique"]


def clean_code(value):
    return str(value).replace(".0", "").strip().lstrip("0") or "0"


def score_qualite(param, val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    cfg = SEUILS.get(param)
    if cfg is None:
        return None
    inv = cfg.get("inv", False)
    seuils = cfg.get("vals")
    if inv == "ph":
        if 7.0 <= val <= 8.0:
            return CLASSES[0]
        if 6.5 <= val < 7.0 or 8.0 < val <= 8.5:
            return CLASSES[1]
        if 6.0 <= val < 6.5 or 8.5 < val <= 9.0:
            return CLASSES[2]
        if 5.5 <= val < 6.0 or 9.0 < val <= 9.5:
            return CLASSES[3]
        return CLASSES[4]
    if seuils is None:
        return None
    if inv:
        if val >= seuils[0]:
            return CLASSES[0]
        if val >= seuils[1]:
            return CLASSES[1]
        if val >= seuils[2]:
            return CLASSES[2]
        if val >= seuils[3]:
            return CLASSES[3]
        return CLASSES[4]
    if val <= seuils[0]:
        return CLASSES[0]
    if val <= seuils[1]:
        return CLASSES[1]
    if val <= seuils[2]:
        return CLASSES[2]
    if val <= seuils[3]:
        return CLASSES[3]
    return CLASSES[4]


def est_depassement(param, val):
    return score_qualite(param, val) in {"Mauvaise", "Critique"}


def confiance_from_mae(mae, ymoy):
    if mae is None:
        return "aucune"
    if ymoy == 0:
        return "faible"
    ratio = mae / (abs(ymoy) + 1e-9)
    if ratio < 0.10:
        return "haute"
    if ratio < 0.25:
        return "moyenne"
    return "faible"
