"""
VisEauOise - dashboard.export_config
Export de config.yaml vers dashboard/config.json.

Le dashboard est statique (HTML/JS sans build system). Pour eviter la
duplication des metadonnees (params, seuils, classes, modeles) dans
plusieurs pages HTML, on genere un unique JSON que les pages fetchent
au chargement.

Source unique : config.yaml. Sortie : dashboard/config.json (committee).
"""

import json
from datetime import datetime, timezone

from viseauoise.config import load_config, resolve_path, setup_logging

CFG = load_config()
log = setup_logging(CFG, name="export_dashboard_config")

OUTPUT_PATH = resolve_path("dashboard/config.json")

CLASSES = ["Excellente", "Bonne", "Moyenne", "Mauvaise", "Critique"]


def _sandre_by_label(params):
    """Inverse la table parametres (code_sandre -> label) en label -> code."""
    return {label: str(code) for code, label in params.items()}


def _build_steps(seuil_cfg, classes_items):
    """
    Reproduit la logique score_qualite en Python pour pre-calculer les
    'steps' consommes par le front (evite de dupliquer la logique en JS).

    Retourne une liste de {max, classe, couleur} ordonnee, utilisable
    directement par un `for (s of steps) if (val <= s.max) return s.classe`.
    """
    vals = seuil_cfg.get("vals")
    inv = seuil_cfg.get("inv", False)
    sentinel = 9999

    def _step(max_value, classe):
        return {
            "max": max_value,
            "classe": classe,
            "couleur": classes_items[classe]["couleur"],
        }

    if inv == "ph":
        return [
            _step(5.5, "Critique"),
            _step(6.0, "Mauvaise"),
            _step(6.5, "Moyenne"),
            _step(8.0, "Excellente"),
            _step(8.5, "Bonne"),
            _step(9.0, "Moyenne"),
            _step(9.5, "Mauvaise"),
            _step(sentinel, "Critique"),
        ]

    if vals is None:
        return []

    if inv:
        # Inversé : plus c'est haut, mieux c'est (oxygène, saturation)
        return [
            _step(vals[3], "Critique"),
            _step(vals[2], "Mauvaise"),
            _step(vals[1], "Moyenne"),
            _step(vals[0], "Bonne"),
            _step(sentinel, "Excellente"),
        ]

    # Standard : plus c'est bas, mieux c'est
    return [
        _step(vals[0], "Excellente"),
        _step(vals[1], "Bonne"),
        _step(vals[2], "Moyenne"),
        _step(vals[3], "Mauvaise"),
        _step(sentinel, "Critique"),
    ]


def _build_parametres(cfg, classes_items):
    sandre = _sandre_by_label(cfg["parametres"])
    meta = cfg["parametres_meta"]
    seuils = cfg["seuils"]
    indicateurs_cles = set(cfg["indicateurs_cles_public"])

    resultat = {}
    for label, m in meta.items():
        seuil_param = seuils.get(label, {"vals": None, "inv": False})
        steps = _build_steps(seuil_param, classes_items)

        # Enrichit les impacts avec la couleur de fond rgba derivee de la classe
        impacts = {}
        for classe, imp in m.get("impacts", {}).items():
            impacts[classe] = {
                "icon": imp["icon"],
                "text": imp["text"],
                "bg": _hex_to_rgba(classes_items[classe]["couleur"], 0.08),
            }

        # Ranges (label lisible par classe)
        ranges = {}
        for classe, rng in m.get("ranges", {}).items():
            ranges[classe] = {
                "range": rng,
                "couleur": classes_items[classe]["couleur"],
            }

        resultat[label] = {
            "code_sandre": sandre.get(label),
            "label": label,
            "label_court": m.get("label_court", label),
            "abbr": m["abbr"],
            "unite": m["unite"],
            "categorie": m["categorie"],
            "indicateur_cle": label in indicateurs_cles,
            "icon": m["icon"],
            "couleur": m["couleur"],
            "tagline": m.get("tagline", ""),
            "desc_courte": m.get("desc_courte", ""),
            "description": m.get("description", ""),
            "seuils": {
                "vals": seuil_param.get("vals"),
                "inv": seuil_param.get("inv", False),
                "steps": steps,
            },
            "ranges": ranges,
            "impacts": impacts,
        }

    return resultat


def _hex_to_rgba(hex_color, alpha):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def build_payload(cfg):
    classes_items = cfg["classes_qualite"]
    classes_ordre = cfg.get("classes_ordre", CLASSES)

    payload = {
        "meta": {
            "version": "1.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source": "config.yaml",
            "ml_version": cfg.get("ml", {}).get("version"),
        },
        "classes": {
            "ordre": classes_ordre,
            "items": classes_items,
        },
        "modeles": cfg["modeles"],
        "indicateurs_cles_public": cfg["indicateurs_cles_public"],
        "parametres": _build_parametres(cfg, classes_items),
    }
    return payload


def main():
    log.info("=== Export dashboard config ===")

    payload = build_payload(CFG)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    log.info(f"Ecrit : {OUTPUT_PATH}")
    log.info(f"  Classes         : {len(payload['classes']['items'])}")
    log.info(f"  Modeles         : {len(payload['modeles']['items'])}")
    log.info(f"  Parametres      : {len(payload['parametres'])}")
    log.info(f"  Indicateurs cles: {len(payload['indicateurs_cles_public'])}")


if __name__ == "__main__":
    main()
