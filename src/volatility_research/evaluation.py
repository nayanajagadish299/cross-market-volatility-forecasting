import numpy as np
import pandas as pd


def qlike(predicted, observed):
    h, y = np.broadcast_arrays(np.asarray(predicted, float), np.asarray(observed, float))
    if not np.isfinite(h).all() or not np.isfinite(y).all() or (h <= 0).any() or (y < 0).any():
        raise ValueError("Loss inputs require positive predictions and nonnegative finite targets")
    return np.log(h)+y/h


def evaluate(forecasts):
    f = forecasts.copy()
    if f.empty or f.duplicated(["date", "ETF", "model"]).any():
        raise ValueError("Empty or duplicate forecasts")
    f["qlike"] = qlike(f.variance, f.squared_return)
    f["squared_error"] = (f.variance-f.squared_return)**2
    model_sets = f.groupby(["ETF", "date"]).model.agg(set)
    if not model_sets.map(lambda x: x == {"EWMA", "GARCH", "GJR"}).all():
        raise ValueError("Models do not share complete target dates")
    if not f.groupby(["ETF", "date"]).squared_return.nunique().eq(1).all():
        raise ValueError("Models have different realized targets")
    table = f.groupby(["ETF", "model"]).agg(n=("qlike", "size"), mean_qlike=("qlike", "mean"),
        mse=("squared_error", "mean")).reset_index()
    table["rmse_pct2"] = np.sqrt(table.pop("mse"))
    pivot = f.pivot(index="date", columns=["ETF", "model"], values="qlike").sort_index()
    expected = {(etf, m) for etf in ("SPY", "EEM") for m in ("EWMA", "GARCH", "GJR")}
    if set(pivot.columns) != expected or pivot.isna().any().any():
        raise ValueError("ETFs do not share exactly paired dates")
    paired = pd.DataFrame({etf: pivot[(etf, "GJR")]-pivot[(etf, "GARCH")] for etf in ("SPY", "EEM")})
    paired["contrast"] = paired.EEM-paired.SPY
    return f, table, paired
