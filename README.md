# VisEauOise

Plateforme de surveillance et de prediction de la qualite des eaux de surface autour de Beauvais (Oise), avec pipeline Python, enrichissement meteo/SIG et dashboard HTML interactif.

## Architecture du pipeline

```
API Hub'Eau ──► 01_stations ──► 02_analyses ──► 05_compression
                                                       │
API Open-Meteo ──► 03_meteo ─────────────────┐        │
                                              ▼        ▼
                                         04_master ◄───┘
                                              │
                            04b_corriger ◄────┘
                                  │
ArcGIS Pro ──► 07_sig ──► 04c_integrer_sig
                                  │
                            06_predictions_ml
                                  │
                         predictions.json ──► Dashboard HTML
```

## Modeles ML (v6.0)

Le moteur de predictions utilise **5 modeles** selectionnes automatiquement par backtest walk-forward :

| Modele | Type | Description |
|--------|------|-------------|
| **LightGBM** | Global | Gradient boosting rapide, gere les NaN, features meteo/SIG/lags |
| **XGBoost** | Global | Gradient boosting classique, regularisation L1/L2 |
| **RandomForest** | Global | Baseline robuste, feature importance interpretable |
| **Prophet** | Local | Series temporelles bayesiennes, saisonnalite automatique |
| **SARIMA** | Local | Modele statistique saisonnier, benchmark statistique |

- **Modeles globaux** : entraines sur toutes les stations, exploitent meteorologie + SIG + features temporelles
- **Modeles locaux** : entraines par couple station/parametre, specialises en saisonnalite
- **Selection** : le modele avec la plus faible MAE sur backtest walk-forward est retenu

## Prerequis

- Python 3.11+
- ArcGIS Pro avec `arcpy` pour l'etape SIG uniquement (optionnel)

## Installation

```bash
# Environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\Activate.ps1  # Windows PowerShell

# Installation complete (tous les modeles ML)
pip install -r requirements.txt

# OU installation minimale (pipeline + RandomForest uniquement)
pip install -r requirements-core.txt

# OU installation ML avancee separee
pip install -r requirements-core.txt -r requirements-ml.txt
```

## Configuration

Toute la configuration est centralisee dans `config.yaml` :
- Chemins des fichiers (relatifs a la racine du projet)
- URLs des APIs (Hub'Eau, ADES, Open-Meteo)
- Zone geographique et parametres temporels
- Hyperparametres ML et seuils de qualite

## Pipeline d'execution

```bash
# 1. Recuperer les stations
python scripts/01_recuperer_stations.py

# 2. Telecharger les analyses Hub'Eau / ADES (reprise automatique)
python scripts/02_recuperer_analyses.py

# 3. Compresser et dedupliquer
python scripts/05_compresser_analyses_v2.py

# 4. Telecharger la meteo Open-Meteo (reprise automatique)
python scripts/03_recuperer_meteo.py

# 5. Construire la table maitre
python scripts/04_construire_master.py

# 6. Corriger les valeurs manquantes
python scripts/04b_corriger_master.py

# 6bis. Exporter l'indicateur de fiabilite par station (pour le dashboard)
python scripts/09_export_station_quality.py

# 7. (Optionnel) Contexte SIG dans ArcGIS Pro
python scripts/07_contexte_sig.py

# 8. (Optionnel) Integrer le SIG dans le master
python scripts/04c_integrer_sig_master.py

# 9. Entrainer les modeles et generer les predictions
python scripts/06_predictions_ml.py

# 10. Servir le dashboard
python -m http.server 8000
# Ouvrir : http://localhost:8000/dashboard/index.html
```

## Tests

```bash
pytest tests/ -v
```

## Structure du projet

```
VisEauOise/
├── config.yaml              # Configuration centralisee
├── requirements.txt         # Dependances completes
├── requirements-core.txt    # Dependances minimales
├── requirements-ml.txt      # Dependances ML avancees
├── scripts/
│   ├── config_loader.py     # Module de configuration partagee
│   ├── 01_recuperer_stations.py
│   ├── 02_recuperer_analyses.py
│   ├── 03_recuperer_meteo.py
│   ├── 04_construire_master.py
│   ├── 04b_corriger_master.py
│   ├── 04c_integrer_sig_master.py
│   ├── 05_compresser_analyses_v2.py
│   ├── 06_predictions_ml.py     # Moteur ML 5 modeles (v6.0)
│   └── 07_contexte_sig.py       # ArcGIS Pro uniquement
├── dashboard/
│   ├── index.html               # Page d'accueil
│   ├── public.html              # Carte interactive
│   ├── analyse.html             # Analyse scientifique
│   ├── methodologie.html        # Documentation methodologique
│   └── dashboard-metrics.js     # Metriques dynamiques
├── data/
│   ├── raw/                     # Donnees brutes (non versionnees)
│   └── processed/               # master_table.csv, predictions.json
├── tests/                       # Tests pytest
├── docs/                        # Documentation complementaire
└── .github/workflows/ci.yml    # Integration continue
```

## Donnees

- **32 parametres** surveilles (physico-chimiques, nutriments, metaux lourds, pesticides)
- **~200 stations** dans un rayon de 40 km autour de Beauvais
- **20 ans** d'historique (2006-2026)
- **5 classes de qualite** : Excellente, Bonne, Moyenne, Mauvaise, Critique
- **17 features hydro-meteorologiques** calculees (cumuls, rolling, jours secs, etc.)

## Sources de donnees

- [Hub'Eau - Qualite des rivieres](https://hubeau.eaufrance.fr/page/api-qualite-cours-deau) (NAIADES)
- [Hub'Eau - ADES](https://hubeau.eaufrance.fr/page/api-qualite-nappes) (eaux souterraines)
- [Open-Meteo](https://open-meteo.com/) (meteorologie historique)
- Sentinel-2 / Copernicus (occupation des sols, MNT)
- BRGM WFS (geologie)

## Projet

MIR 2024-2025 — UniLaSalle Beauvais
