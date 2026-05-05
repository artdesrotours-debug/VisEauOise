"""
Entry point: moteur de predictions ML multi-modeles.
Logique dans viseauoise.ml.pipeline.

5 modeles testes par backtest walk-forward :
  - 3 globaux : LightGBM, XGBoost, RandomForest
  - 2 locaux  : Prophet, SARIMA

Selection automatique du meilleur modele par MAE.
"""

from viseauoise.ml.pipeline import main

if __name__ == "__main__":
    main()
