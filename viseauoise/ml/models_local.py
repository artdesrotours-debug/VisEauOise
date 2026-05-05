"""
VisEauOise ML — Modeles locaux (Prophet, SARIMA).
Entraines par couple station-parametre, specialises en saisonnalite.
"""

import numpy as np
import pandas as pd

from .config import BACKTEST_FOLDS, HORIZON_LONG, MIN_POINTS_LOCAL, log

try:
    from prophet import Prophet
    USE_PROPHET = True
except ImportError:
    USE_PROPHET = False
    log.warning("prophet non installe — Prophet desactive")

try:
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    USE_SARIMA = True
except ImportError:
    USE_SARIMA = False
    log.warning("statsmodels non installe — SARIMA desactive")


def forecast_prophet_monthly(series_model, horizon):
    if not USE_PROPHET or len(series_model) < MIN_POINTS_LOCAL:
        return {}
    try:
        df_ph = pd.DataFrame({"ds": series_model.index, "y": series_model.values})
        model = Prophet(
            yearly_seasonality=True, weekly_seasonality=False,
            daily_seasonality=False, interval_width=0.8,
            n_changepoints=min(8, max(len(df_ph) // 3, 1)),
            changepoint_prior_scale=0.05,
        )
        model.fit(df_ph)
        future = model.make_future_dataframe(periods=horizon, freq="M")
        fc = model.predict(future).tail(horizon).reset_index(drop=True)
        preds = {}
        for i, row in fc.iterrows():
            step = i + 1
            preds[step] = {
                "date": row["ds"].strftime("%Y-%m-%d"),
                "valeur": max(0.0, float(row["yhat"])),
                "bas": max(0.0, float(row["yhat_lower"])),
                "haut": max(0.0, float(row["yhat_upper"])),
            }
        return preds
    except Exception as exc:
        log.warning(f"Prophet echec : {exc}")
        return {}


def forecast_sarima_monthly(series_model, horizon):
    if not USE_SARIMA or len(series_model) < MIN_POINTS_LOCAL:
        return {}
    try:
        y = series_model.values.astype(float)
        n = len(y)
        if n >= 24:
            order, seasonal = (1, 1, 1), (1, 0, 1, 12)
        elif n >= 12:
            order, seasonal = (1, 1, 1), (0, 0, 0, 0)
        else:
            order, seasonal = (1, 0, 1), (0, 0, 0, 0)
        model = SARIMAX(y, order=order, seasonal_order=seasonal,
                        enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
        fc = model.get_forecast(steps=horizon)
        # y etant un numpy array, predicted_mean/conf_int renvoient aussi du numpy : indexer par [i], pas .iloc.
        mean = fc.predicted_mean
        ci = fc.conf_int(alpha=0.2)
        preds = {}
        for i in range(horizon):
            step = i + 1
            preds[step] = {
                "date": (series_model.index[-1] + pd.offsets.MonthEnd(step)).strftime("%Y-%m-%d"),
                "valeur": max(0.0, float(mean[i])),
                "bas": max(0.0, float(ci[i, 0])),
                "haut": max(0.0, float(ci[i, 1])),
            }
        return preds
    except Exception as exc:
        log.warning(f"SARIMA echec : {exc}")
        return {}


def backtest_local_model(series_model, series_obs, forecast_fn):
    cutoffs = []
    valid_dates = series_obs.dropna().index.tolist()
    for cutoff in valid_dates:
        train_obs = series_obs.loc[:cutoff].dropna()
        if len(train_obs) >= MIN_POINTS_LOCAL:
            cutoffs.append(cutoff)
    if len(cutoffs) > BACKTEST_FOLDS:
        cutoffs = cutoffs[-BACKTEST_FOLDS:]
    erreurs = []
    for cutoff in cutoffs:
        train_series = series_model.loc[:cutoff]
        preds = forecast_fn(train_series, HORIZON_LONG)
        for horizon in range(1, HORIZON_LONG + 1):
            target_date = cutoff + pd.offsets.MonthEnd(horizon)
            if target_date not in series_obs.index or pd.isna(series_obs.loc[target_date]) or horizon not in preds:
                continue
            erreurs.append(abs(float(series_obs.loc[target_date]) - float(preds[horizon]["valeur"])))
    return float(np.mean(erreurs)) if erreurs else None
