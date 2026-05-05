"""
VisEauOise - Genere deux figures pour le PowerPoint de soutenance.

Sorties :
  - output/exemple_prediction.png      (1600x900, dpi 200)
  - output/feature_importance_top10.png(1400x900, dpi 200)

Palette teal / cyan / sable (charte VisEauOise soutenance) :
  - teal     : #0E5C6F   (prediction centrale, barres importance)
  - cyan     : #3BA9C9   (intervalle de confiance, categorie lag)
  - charcoal : #1A2932   (courbe historique, texte)
  - sable    : #EDE4D0   (fond zone d'entrainement)

Usage :
  python scripts/10_figures_soutenance.py

Reproductibilite :
  - Figure 1 : lit data/processed/predictions.json (sortie du script 06).
  - Figure 2 : recharge le master + meteo, reconstruit le panel mensuel
               via viseauoise.ml.features et entraine RF + LightGBM + XGBoost
               sur le parametre 'Nitrates' (horizon = 1 mois).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use("Agg")  # backend headless, evite Tk sur Windows
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from viseauoise.ml.config import SEUILS  # noqa: E402
from viseauoise.ml.data_loader import aggregate_monthly_meteo  # noqa: E402
from viseauoise.ml.features import build_monthly_panel, encode_features  # noqa: E402
from viseauoise.ml.quality import clean_code  # noqa: E402

OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

PRED_PATH = ROOT / "data" / "processed" / "predictions.json"
MASTER_PATH = ROOT / "data" / "processed" / "master_table.csv"

# ----------- Palette ------------------------------------------------------
TEAL = "#0E5C6F"
CYAN = "#3BA9C9"
CHARCOAL = "#1A2932"
SABLE = "#EDE4D0"
SABLE_DARK = "#D9CDB1"

# Couleurs des chips (categories de features)
CAT_COLORS = {
    "lag":         "#3BA9C9",   # cyan
    "temporel":    "#F4A261",   # sable orange
    "meteo":       "#52B788",   # vert
    "spatial":     "#9B5DE5",   # violet
    "contextuel":  "#0E5C6F",   # teal
    "autre":       "#9AA0A6",
}
CAT_LABELS = {
    "lag": "Lag",
    "temporel": "Temporel",
    "meteo": "Meteo",
    "spatial": "Spatial",
    "contextuel": "Contextuel",
    "autre": "Autre",
}

# Police : Calibri si dispo, sinon DejaVu Sans
_available = {f.name for f in fm.fontManager.ttflist}
FONT_FAMILY = "Calibri" if "Calibri" in _available else "DejaVu Sans"
mpl.rcParams.update({
    "font.family": FONT_FAMILY,
    "axes.edgecolor": CHARCOAL,
    "axes.labelcolor": CHARCOAL,
    "xtick.color": CHARCOAL,
    "ytick.color": CHARCOAL,
    "text.color": CHARCOAL,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# ==========================================================================
# FIGURE 1 - Exemple de prediction
# ==========================================================================
def figure_exemple_prediction(
    station_code: str = "3165020",       # Le Therain a Rochy-Conde 2 (Beauvaisis)
    parametre: str = "Nitrates",
    annees_historique: int = 7,           # zoom sur 7 dernieres annees + horizon
):
    with PRED_PATH.open(encoding="utf-8") as f:
        payload = json.load(f)

    station = payload["stations"][station_code]
    nit = station["params"][parametre]
    libelle = station["libelle_station"]
    modele = nit["meilleur_modele"]
    seuils = SEUILS[parametre]["vals"]   # ex Nitrates : [10, 25, 50, 100]

    hist = pd.DataFrame(nit["historique"])
    hist["date"] = pd.to_datetime(hist["date"], format="%Y-%m") + pd.offsets.MonthEnd(0)
    hist = hist.sort_values("date").reset_index(drop=True)

    preds = pd.DataFrame(nit["predictions"])
    preds["date"] = pd.to_datetime(preds["date"])
    preds = preds.sort_values("date").reset_index(drop=True)

    # Continuite visuelle : on prefixe les preds par le dernier point observe
    last_obs = hist.iloc[-1]
    bridge = pd.DataFrame([{
        "date": last_obs["date"],
        "valeur": last_obs["valeur"],
        "bas": last_obs["valeur"],
        "haut": last_obs["valeur"],
    }])
    preds_plot = pd.concat([bridge, preds[["date", "valeur", "bas", "haut"]]],
                           ignore_index=True)

    # Zoom temporel
    date_min = hist["date"].max() - pd.DateOffset(years=annees_historique)
    hist_zoom = hist[hist["date"] >= date_min]

    # ---- Figure ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
    fig.patch.set_facecolor("white")

    x_train_min = hist_zoom["date"].min()
    x_train_max = hist["date"].max()
    x_pred_max = preds["date"].max()
    pad = pd.Timedelta(days=20)
    ax.set_xlim(x_train_min - pad, x_pred_max + pad)

    # Bornes Y un peu generees autour des seuils utiles
    y_obs_max = max(hist_zoom["valeur"].max(), preds["haut"].max())
    y_obs_min = min(hist_zoom["valeur"].min(), preds["bas"].min())
    ymax = max(y_obs_max * 1.15, seuils[1] * 1.4)
    ymin = max(0, y_obs_min - 3)
    ax.set_ylim(ymin, ymax)

    # ---- Fond zone d'entrainement (sable tres pale) ---------------------
    ax.axvspan(x_train_min - pad, x_train_max, color=SABLE, alpha=0.55, zorder=0)
    # Petit marqueur de la frontiere train / pred
    ax.axvline(x_train_max, color=SABLE_DARK, lw=1, ls="-", alpha=0.9, zorder=1)

    # ---- Lignes seuils DCE ---------------------------------------------
    seuil_labels = ["Excellente | Bonne", "Bonne | Moyenne",
                    "Moyenne | Mauvaise", "Mauvaise | Critique"]
    for s, lbl in zip(seuils, seuil_labels):
        if ymin <= s <= ymax:
            ax.axhline(s, color=CHARCOAL, lw=0.7, ls=(0, (4, 4)),
                       alpha=0.45, zorder=1)
            ax.text(x_pred_max + pad * 0.4, s, f"{lbl}  {s} mg/L",
                    fontsize=7.5, va="center", ha="left",
                    color=CHARCOAL, alpha=0.8)

    # ---- Courbe historique (charcoal, fin) -----------------------------
    ax.plot(hist_zoom["date"], hist_zoom["valeur"],
            color=CHARCOAL, lw=1.1, marker="o", ms=2.6,
            mfc=CHARCOAL, mec="white", mew=0.4,
            label="Historique observe", zorder=3)

    # ---- Bande IC + courbe predite -------------------------------------
    ax.fill_between(preds_plot["date"], preds_plot["bas"], preds_plot["haut"],
                    color=CYAN, alpha=0.30, lw=0,
                    label="Intervalle de confiance", zorder=2)
    ax.plot(preds_plot["date"], preds_plot["valeur"],
            color=TEAL, lw=2.4, label=f"Prediction {modele}", zorder=4)
    ax.plot(preds["date"], preds["valeur"],
            "o", color=TEAL, ms=3.2, mec="white", mew=0.5, zorder=5)

    # ---- Annotations train / prediction --------------------------------
    y_top = ymax - (ymax - ymin) * 0.04
    ax.text(x_train_min, y_top, "ZONE D'ENTRAINEMENT",
            fontsize=8, fontweight="bold", color=CHARCOAL, alpha=0.55,
            va="top", ha="left")
    pred_mid = x_train_max + (x_pred_max - x_train_max) / 2
    ax.text(pred_mid, y_top, "HORIZON DE PREDICTION (12 mois)",
            fontsize=8, fontweight="bold", color=TEAL, alpha=0.85,
            va="top", ha="center")

    # ---- Axes minimalistes ---------------------------------------------
    ax.set_ylabel(f"{parametre} (mg/L)", fontsize=10)
    ax.tick_params(axis="both", labelsize=8.5, length=3)
    ax.spines["left"].set_color(CHARCOAL)
    ax.spines["bottom"].set_color(CHARCOAL)
    ax.grid(axis="y", color=CHARCOAL, alpha=0.06, lw=0.6, zorder=0)

    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[1, 7]))

    # ---- Titre ----------------------------------------------------------
    libelle_clean = libelle.title().replace(" A ", " a ").replace(" Le ", " le ")
    title = f"{parametre} - Station {station_code} ({libelle_clean})"
    sub = f"Modele retenu : {modele}  |  Confiance {nit['confiance']}  |  MAE {nit['tous_modeles_mae'][modele]} mg/L"
    fig.suptitle(title, x=0.06, y=0.97, ha="left",
                 fontsize=12, fontweight="bold", color=CHARCOAL)
    ax.set_title(sub, loc="left", fontsize=9, color=CHARCOAL, alpha=0.75, pad=8)

    # ---- Legende --------------------------------------------------------
    legend = ax.legend(loc="lower left", fontsize=8.2, frameon=False,
                       ncol=3, handlelength=2.5, columnspacing=1.4,
                       borderaxespad=0.4)

    # Bord droit pour laisser place aux labels seuils
    fig.subplots_adjust(left=0.07, right=0.84, top=0.88, bottom=0.10)

    out = OUTPUT_DIR / "exemple_prediction.png"
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"[OK] Figure 1 -> {out.relative_to(ROOT)}")


# ==========================================================================
# FIGURE 2 - Feature importance top 10
# ==========================================================================
def categorize_feature(name: str) -> str:
    n = name.lower()
    if (n.startswith(("lag", "roll", "std"))
            or n in ("delta_1m", "seasonal_gap", "current_level")):
        return "lag"
    if n in ("mois", "annee", "trimestre", "sin_mois", "cos_mois", "trend",
             "months_since_obs", "n_obs_mois"):
        return "temporel"
    if (n.startswith(("precip", "pluie", "temp", "amplitude", "jours_secs"))
            or "_mm" in n or "_c" in n):
        return "meteo"
    if n in ("pente_moy_deg", "latitude", "longitude"):
        return "spatial"
    if n.startswith(("pct_", "geol_")):
        return "contextuel"
    return "autre"


PRETTY = {
    "lag1": "lag 1 mois",
    "lag2": "lag 2 mois",
    "lag3": "lag 3 mois",
    "lag6": "lag 6 mois",
    "lag12": "lag 12 mois",
    "roll3": "moyenne 3 mois",
    "roll6": "moyenne 6 mois",
    "roll12": "moyenne 12 mois",
    "std3": "ecart-type 3 mois",
    "std6": "ecart-type 6 mois",
    "delta_1m": "delta 1 mois",
    "seasonal_gap": "ecart saisonnier (12m)",
    "current_level": "niveau courant",
    "trend": "tendance temporelle",
    "sin_mois": "saisonnalite (sin)",
    "cos_mois": "saisonnalite (cos)",
    "mois": "mois",
    "annee": "annee",
    "trimestre": "trimestre",
    "months_since_obs": "mois depuis derniere obs.",
    "n_obs_mois": "nb obs. dans le mois",
    "pente_moy_deg": "pente moyenne (deg)",
    "precip_sum_mois_mm": "pluie cumul mois",
    "pluie_jours_mois": "jours pluvieux mois",
    "temp_moy_mois_c": "temperature moy. mois",
    "temp_max_mois_c": "temperature max mois",
    "temp_min_mois_c": "temperature min mois",
    "amplitude_moy_mois_c": "amplitude thermique",
    "pluie_cumul_7j_max": "pluie cumul 7j",
    "pluie_cumul_30j_fin": "pluie cumul 30j",
    "temp_moy_30j_fin": "temp. moyenne 30j",
    "pluie_temp_ratio_30j_fin": "ratio pluie/temp 30j",
    "jours_secs_consecutifs_fin": "jours secs consecutifs",
    "precip_3m_sum_mm": "pluie cumul 3 mois",
    "precip_6m_sum_mm": "pluie cumul 6 mois",
    "pluie_jours_3m": "jours pluvieux 3 mois",
    "temp_3m_mean_c": "temp. moyenne 3 mois",
    "temp_6m_mean_c": "temp. moyenne 6 mois",
    "precip_anomalie_pct": "anomalie pluie (%)",
}


def _train_and_get_importances(panel: pd.DataFrame, feature_cols: list[str], horizon: int = 1):
    """Entraine RF + LGBM + XGB sur l'ensemble du panel pour un horizon donne.
    Retourne un DataFrame avec une colonne d'importance normalisee par modele."""
    from sklearn.ensemble import RandomForestRegressor
    import lightgbm as lgb
    import xgboost as xgb

    ds = panel.copy()
    ds["target"] = ds.groupby("code_station")["resultat_obs"].shift(-horizon)
    ds = ds[(ds["is_observed"] == 1) & ds["target"].notna()].copy()
    if len(ds) < 50:
        raise RuntimeError(f"Pas assez de donnees pour entrainer (n={len(ds)})")

    X, _ = encode_features(ds, feature_cols)
    y = ds["target"].astype(float)

    # On entraine sur toutes les colonnes (features + station_dummies)
    # mais on n'agrege l'importance QUE sur les feature_cols.
    models = {
        "RandomForest": RandomForestRegressor(
            n_estimators=300, max_depth=10, min_samples_leaf=3,
            random_state=42, n_jobs=-1),
        "LightGBM": lgb.LGBMRegressor(
            learning_rate=0.03, n_estimators=300, num_leaves=31,
            min_child_samples=10, subsample=0.9, colsample_bytree=0.9,
            random_state=42, verbose=-1),
        "XGBoost": xgb.XGBRegressor(
            learning_rate=0.03, n_estimators=300, max_depth=6,
            min_child_weight=5, subsample=0.9, colsample_bytree=0.9,
            random_state=42, verbosity=0, tree_method="hist"),
    }

    df_imp = pd.DataFrame({"feature": feature_cols})
    for nom, model in models.items():
        print(f"  - entrainement {nom}...")
        model.fit(X, y)
        # X.columns conserve l'ordre des feature_cols + station dummies
        importances = pd.Series(model.feature_importances_, index=X.columns)
        # On prend uniquement les features (pas les st_*)
        importances = importances.reindex(feature_cols).fillna(0.0)
        # Normalisation pour comparer entre modeles (max -> 1)
        if importances.sum() > 0:
            importances = importances / importances.sum()
        df_imp[nom] = importances.values
    return df_imp


def figure_feature_importance(parametre: str = "Nitrates"):
    print(f"[Figure 2] Construction du panel pour {parametre}...")
    df = pd.read_csv(MASTER_PATH, low_memory=False)
    df["date_prelevement"] = pd.to_datetime(df["date_prelevement"], errors="coerce")
    df["resultat"] = pd.to_numeric(df["resultat"], errors="coerce")
    df["code_station"] = df["code_station"].apply(clean_code)
    df = df.dropna(subset=["date_prelevement", "resultat", "label_param"])

    station_meta_cols = ["code_station", "libelle_station", "latitude", "longitude",
                         "libelle_commune", "nom_cours_eau"]
    station_static_cols = [c for c in df.columns
                           if c.startswith("pct_") or c.startswith("geol_") or c == "pente_moy_deg"]
    station_static = (
        df.sort_values("date_prelevement")
        [station_meta_cols + station_static_cols]
        .drop_duplicates("code_station", keep="last")
        .copy()
    )
    for col in ["latitude", "longitude"] + station_static_cols:
        if col in station_static.columns:
            station_static[col] = pd.to_numeric(station_static[col], errors="coerce")

    monthly_meteo = aggregate_monthly_meteo()
    df_param = df[df["label_param"] == parametre].copy()
    panel, feature_cols = build_monthly_panel(df_param, monthly_meteo, station_static, parametre)
    print(f"  panel : {len(panel)} mois, {len(feature_cols)} features, "
          f"{panel['code_station'].nunique()} stations")

    df_imp = _train_and_get_importances(panel, feature_cols, horizon=1)
    df_imp["mean"] = df_imp[["RandomForest", "LightGBM", "XGBoost"]].mean(axis=1)
    df_imp["category"] = df_imp["feature"].map(categorize_feature)
    df_imp["pretty"] = df_imp["feature"].map(lambda x: PRETTY.get(x, x))

    top = df_imp.sort_values("mean", ascending=False).head(10).reset_index(drop=True)
    print("[Figure 2] Top 10 :")
    for _, row in top.iterrows():
        print(f"  {row['pretty']:32s} {row['mean']:.4f}  [{row['category']}]")

    # ---- Figure ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.0, 4.5), dpi=200)
    fig.patch.set_facecolor("white")

    top_plot = top.iloc[::-1].reset_index(drop=True)   # plus grand en haut
    y_pos = np.arange(len(top_plot))
    ax.barh(y_pos, top_plot["mean"],
            color=TEAL, edgecolor="white", lw=0.5, height=0.62, zorder=3)

    # Limites X avec marge a droite pour les valeurs
    xmax = top_plot["mean"].max() * 1.16
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, len(top_plot) - 0.4)

    # Pills colorees (= label de la feature, fond colore selon categorie)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([])
    pill_w = xmax * 0.32
    pill_x = -pill_w - xmax * 0.015   # juste a gauche de l'axe Y
    pill_h = 0.52

    for y, (_, row) in zip(y_pos, top_plot.iterrows()):
        cat = row["category"]
        color = CAT_COLORS.get(cat, CAT_COLORS["autre"])
        pill = FancyBboxPatch(
            (pill_x, y - pill_h / 2), pill_w, pill_h,
            boxstyle="round,pad=0.005,rounding_size=0.08",
            mutation_aspect=0.4,
            linewidth=0, facecolor=color, alpha=0.92,
            transform=ax.transData, clip_on=False, zorder=4,
        )
        ax.add_patch(pill)
        ax.text(pill_x + pill_w - xmax * 0.01, y, row["pretty"],
                fontsize=8.8, fontweight="bold", color="white",
                ha="right", va="center", clip_on=False, zorder=5)
        # Valeur a droite de la barre
        ax.text(row["mean"] + xmax * 0.012, y, f"{row['mean']*100:.1f}%",
                fontsize=8.8, va="center", ha="left",
                color=CHARCOAL, fontweight="bold", zorder=5)

    # Axes minimalistes
    ax.set_xlabel("Importance relative (somme normalisee a 100% par modele)",
                  fontsize=9, color=CHARCOAL, labelpad=6)
    ax.tick_params(axis="x", labelsize=8, length=3)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(CHARCOAL)
    ax.grid(axis="x", color=CHARCOAL, alpha=0.07, lw=0.6, zorder=0)

    # Titre
    fig.suptitle(f"Top 10 des features - parametre {parametre}",
                 x=0.04, y=0.96, ha="left", fontsize=12,
                 fontweight="bold", color=CHARCOAL)
    ax.set_title("Importance moyennee sur RandomForest + LightGBM + XGBoost (horizon 1 mois)",
                 loc="left", fontsize=8.5, color=CHARCOAL, alpha=0.75, pad=8)

    # Legende des categories (toutes les categories pour la pedagogie)
    handles = [
        plt.Line2D([0], [0], marker="s", linestyle="",
                   markersize=9, color=CAT_COLORS[c], label=CAT_LABELS[c])
        for c in ["lag", "temporel", "meteo", "spatial", "contextuel"]
    ]
    fig.legend(handles=handles, loc="lower center",
               bbox_to_anchor=(0.5, 0.005),
               ncol=5, frameon=False, fontsize=8.5,
               handletextpad=0.4, columnspacing=1.6)

    fig.subplots_adjust(left=0.30, right=0.96, top=0.88, bottom=0.20)

    out = OUTPUT_DIR / "feature_importance_top10.png"
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"[OK] Figure 2 -> {out.relative_to(ROOT)}")


# ==========================================================================
def main():
    print("=" * 60)
    print("VisEauOise - Generation des figures pour la soutenance")
    print(f"Police       : {FONT_FAMILY}")
    print(f"Sortie       : {OUTPUT_DIR}")
    print("=" * 60)
    figure_exemple_prediction()
    figure_feature_importance()
    print("Termine.")


if __name__ == "__main__":
    main()
