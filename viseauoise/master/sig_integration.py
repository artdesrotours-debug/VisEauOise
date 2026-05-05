"""
VisEauOise - master.sig_integration
Integre stations_context.csv (SIG) dans master_table.csv.
"""

import sys

import pandas as pd

from viseauoise.config import load_config, resolve_path, setup_logging


def clean_code(value):
    return str(value).strip().lstrip("0") or "0"


def series_or_zero(frame, column):
    if column in frame.columns:
        return frame[column].fillna(0.0)
    return pd.Series(0.0, index=frame.index)


def main():
    cfg = load_config()
    log = setup_logging(cfg, name="sig_integration")
    paths = cfg["paths"]

    master_path = resolve_path(paths["master_table"])
    context_path = resolve_path(paths["stations_context"])

    log.info("=== Integration du contexte SIG dans le Master Table ===")

    df = pd.read_csv(master_path, low_memory=False)
    df["code_station"] = df["code_station"].apply(clean_code)
    log.info(f"Master : {len(df)} lignes | {df['code_station'].nunique()} stations")

    if not context_path.exists():
        log.error(f"Fichier introuvable : {context_path}")
        log.error("   -> Lancez d'abord scripts/07_contexte_sig.py dans ArcGIS Pro")
        sys.exit(1)

    ctx = pd.read_csv(context_path)
    ctx["code_station"] = ctx["code_station"].apply(clean_code)

    if "pct_Eau" in ctx.columns and "pct_Eau_permanente" not in ctx.columns:
        ctx = ctx.rename(columns={"pct_Eau": "pct_Eau_permanente"})

    pct_cols_ctx = [c for c in ctx.columns if c.startswith("pct_")]
    for col in pct_cols_ctx:
        ctx[col] = pd.to_numeric(ctx[col], errors="coerce")

    sig_cols = [
        c for c in df.columns
        if c.startswith("pct_") or c.startswith("geol_") or c in ["pente_moy_deg", "geologie", "geologie_simple"]
    ]
    if sig_cols:
        df = df.drop(columns=sig_cols)
        log.info(f"  Anciennes colonnes SIG supprimees : {sig_cols}")

    df = df.merge(ctx, on="code_station", how="left")

    pct_cols = [c for c in df.columns if c.startswith("pct_")]
    if pct_cols:
        pct_presence = df[pct_cols].notna().any(axis=1)
        df.loc[pct_presence, pct_cols] = df.loc[pct_presence, pct_cols].fillna(0.0)

    if "pct_Cultures" in df.columns and "pct_Bati" in df.columns:
        df["pct_Anthropise"] = df["pct_Cultures"].fillna(0) + df["pct_Bati"].fillna(0)
    if "pct_Arbres" in df.columns and "pct_Prairies" in df.columns:
        df["pct_Naturel"] = (
            series_or_zero(df, "pct_Arbres")
            + series_or_zero(df, "pct_Arbustes")
            + series_or_zero(df, "pct_Prairies")
            + series_or_zero(df, "pct_Zones_humides")
            + series_or_zero(df, "pct_Eau_permanente")
        )
    if "pct_Eau_permanente" in df.columns or "pct_Zones_humides" in df.columns:
        df["pct_Humide"] = series_or_zero(df, "pct_Eau_permanente") + series_or_zero(df, "pct_Zones_humides")

    sig_new = [
        c for c in df.columns
        if c.startswith("pct_") or c.startswith("geol_") or c in ["pente_moy_deg", "geologie", "geologie_simple"]
    ]
    for col in sig_new:
        n = df[col].notna().sum()
        log.info(f"  {col:25s} : {n}/{len(df)} ({n / len(df) * 100:.0f}%)")

    if "geologie" in df.columns:
        top_geol = df["geologie"].dropna().value_counts().head(8).index.tolist()
        df["geologie_simple"] = df["geologie"].apply(
            lambda x: x if x in top_geol else "Autre" if pd.notna(x) else None
        )
        dummies = pd.get_dummies(df["geologie_simple"], prefix="geol", dtype=int)
        df = pd.concat([df, dummies], axis=1)
        log.info(f"  Geologie encodee : {dummies.columns.tolist()}")

    df.to_csv(master_path, index=False, encoding="utf-8-sig")
    log.info(f"Master table enrichi sauvegarde : {master_path}")
    log.info(f"   Lignes    : {len(df)}")
    log.info(f"   Colonnes  : {len(df.columns)}")
    log.info("Prochaine etape : relancer scripts/06_predictions_ml.py")


if __name__ == "__main__":
    main()
