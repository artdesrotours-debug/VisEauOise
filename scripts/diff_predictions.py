"""
Diff entre deux predictions.json en tolerant les variations stochastiques.
Usage: python scripts/diff_predictions.py <avant.json> <apres.json>

Exit code 0 si les JSON sont equivalents (modulo epsilon), 1 sinon.
"""

import json
import math
import sys
from pathlib import Path

EPSILON_REL = 0.05  # 5% d'ecart relatif tolere (Prophet/SARIMA stochastiques)
EPSILON_ABS = 0.01  # ecart absolu en dessous duquel on ignore


def values_close(a, b):
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if math.isnan(a) and math.isnan(b):
            return True
        diff = abs(a - b)
        if diff < EPSILON_ABS:
            return True
        rel = diff / (abs(a) + abs(b) + 1e-9)
        return rel < EPSILON_REL
    return a == b


def compare(obj_a, obj_b, path="", ignore_keys=None):
    ignore_keys = ignore_keys or set()
    diffs = []
    if type(obj_a) != type(obj_b):
        diffs.append(f"{path}: type {type(obj_a).__name__} != {type(obj_b).__name__}")
        return diffs
    if isinstance(obj_a, dict):
        keys_a = set(obj_a.keys())
        keys_b = set(obj_b.keys())
        for k in keys_a - keys_b:
            if k not in ignore_keys:
                diffs.append(f"{path}.{k}: present dans avant, absent apres")
        for k in keys_b - keys_a:
            if k not in ignore_keys:
                diffs.append(f"{path}.{k}: present dans apres, absent avant")
        for k in keys_a & keys_b:
            if k in ignore_keys:
                continue
            diffs.extend(compare(obj_a[k], obj_b[k], f"{path}.{k}", ignore_keys))
    elif isinstance(obj_a, list):
        if len(obj_a) != len(obj_b):
            diffs.append(f"{path}: len {len(obj_a)} != {len(obj_b)}")
        for i, (x, y) in enumerate(zip(obj_a, obj_b)):
            diffs.extend(compare(x, y, f"{path}[{i}]", ignore_keys))
    else:
        if not values_close(obj_a, obj_b):
            diffs.append(f"{path}: {obj_a!r} != {obj_b!r}")
    return diffs


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    p_a = Path(sys.argv[1])
    p_b = Path(sys.argv[2])
    with open(p_a, "r", encoding="utf-8") as f:
        a = json.load(f)
    with open(p_b, "r", encoding="utf-8") as f:
        b = json.load(f)

    # Champs a ignorer (timestamps, etc.)
    ignore = {"run_at"}
    diffs = compare(a, b, ignore_keys=ignore)

    n_stations_a = len(a.get("stations", {}))
    n_stations_b = len(b.get("stations", {}))
    print(f"Avant : {n_stations_a} stations | Apres : {n_stations_b} stations")
    print(f"Tolerance : {EPSILON_REL*100:.1f}% relatif, {EPSILON_ABS} absolu")
    print(f"Champs ignores : {ignore}")
    print("")

    if not diffs:
        print("[OK] Les deux JSON sont equivalents (modulo epsilon).")
        sys.exit(0)

    print(f"[KO] {len(diffs)} divergence(s) detectees :")
    for d in diffs:
        print(f"  - {d}")
    sys.exit(1)


if __name__ == "__main__":
    main()
