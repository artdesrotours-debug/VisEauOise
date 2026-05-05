# VisEauOise - Guide d'installation et d'execution

## Prerequis

- **Python 3.10+** (teste avec 3.11/3.12)
- **Node.js 18+** (uniquement pour generer les documents Word/PowerPoint)
- **Connexion internet** (pour les API Hub'Eau, Open-Meteo, et les CDN du dashboard)

## Installation rapide

```bash
# 1. Extraire le ZIP et entrer dans le dossier
cd VisEauOise

# 2. Creer un environnement virtuel
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Installer les dependances
pip install -r requirements.txt
```

## Structure du projet

```
VisEauOise/
  config.yaml              # Configuration centralisee (chemins, API, ML, seuils)
  scripts/
    config_loader.py       # Module partage de chargement config
    01_recuperer_stations.py    # Telecharge les stations depuis Hub'Eau
    02_recuperer_analyses.py    # Telecharge 20 ans d'analyses (resumable)
    03_recuperer_meteo.py       # Telecharge la meteo (Open-Meteo)
    04_construire_master.py     # Construit la table maitre
    04b_corriger_master.py      # Corrige les lacunes
    04c_integrer_sig_master.py  # Integre les donnees SIG
    05_compresser_analyses_v2.py # Compresse les analyses brutes
    06_predictions_ml.py        # Moteur ML multi-modeles (v6.0)
  data/
    processed/
      master_table.csv     # Table analytique (30 250 lignes, ~8.7 Mo)
      predictions.json     # Predictions des 4 modeles (~4 Mo)
  dashboard/
    analyse.html           # Dashboard principal (5 onglets)
    index.html             # Page d'accueil
    carte.html             # Carte interactive Leaflet
    methodologie.html      # Page methodologie
  tests/                   # 22 tests pytest
  docs/                    # Rapport technique + presentation
```

## Executer le pipeline complet (depuis zero)

Les scripts doivent etre executes dans l'ordre. Chaque etape produit un fichier
intermediaire, ce qui permet de reprendre a n'importe quelle etape.

```bash
# Etape 1 : Recuperer les stations (quelques secondes)
python scripts/01_recuperer_stations.py

# Etape 2 : Telecharger les analyses (LONG : 2-6 heures, resumable)
python scripts/02_recuperer_analyses.py

# Etape 3 : Compresser les analyses (quelques minutes)
python scripts/05_compresser_analyses_v2.py

# Etape 4 : Telecharger la meteo (10-30 minutes, resumable)
python scripts/03_recuperer_meteo.py

# Etape 5 : Construire la table maitre (quelques minutes)
python scripts/04_construire_master.py

# Etape 6 : Corriger les lacunes
python scripts/04b_corriger_master.py

# Etape 7 : Entrainer les modeles ML et generer les predictions (~30 min)
python scripts/06_predictions_ml.py
```

## Utiliser les donnees pre-calculees (recommande)

Le ZIP contient deja `master_table.csv` et `predictions.json`.
Il suffit de lancer le dashboard :

```bash
# Lancer le serveur HTTP
cd dashboard
python -m http.server 8000
```

Puis ouvrir dans un navigateur : **http://localhost:8000/analyse.html**

## Re-entrainer les modeles ML

Si vous souhaitez re-generer les predictions avec vos propres parametres :

```bash
# Modifier config.yaml si besoin (horizon, folds, etc.)
# Puis lancer le ML (~30 minutes)
python scripts/06_predictions_ml.py
```

Les predictions seront ecrites dans `data/processed/predictions.json`.
Rafraichir le dashboard pour voir les nouveaux resultats.

## Lancer les tests

```bash
pip install pytest ruff
pytest tests/test_config.py tests/test_qualite.py -v
ruff check scripts/ --select E,F,W --ignore E501
```

## Configuration

Toute la configuration est dans `config.yaml` :
- **zone** : coordonnees et rayon de la zone d'etude
- **ml** : hyperparametres (horizon, folds, marge, seuils min)
- **parametres** : les 32 parametres surveilles (code Sandre -> label)
- **seuils** : seuils de qualite par parametre (5 classes DCE)

## Modeles ML utilises

| Modele | Type | Librairie |
|--------|------|-----------|
| LightGBM | Gradient boosting | lightgbm |
| XGBoost | Gradient boosting | xgboost |
| RandomForest | Bagging | scikit-learn |
| Prophet | Series temporelles bayesiennes | prophet |
| SARIMA | Series temporelles statistiques | statsmodels |

La selection du meilleur modele est automatique par backtest walk-forward.
