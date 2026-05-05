"""
VisEauOise ML — Module de predictions multi-modeles.

5 modeles testes par backtest walk-forward :
  - 3 globaux : LightGBM, XGBoost, RandomForest (toutes stations confondues)
  - 2 locaux  : Prophet, SARIMA (par couple station-parametre)

Selection automatique du meilleur modele par MAE backtest avec marge.
"""

from .pipeline import main

__all__ = ["main"]
