"""Shared target dates, zero-mean variance targets, daily GARCH/GJR updates."""
import numpy as np
import pandas as pd

from .common import validate_frame
from .models import ewma_path, fit_forecast, update


def forecast(returns, start, end, settings, window=None):
    validate_frame(returns)
    returns = returns.loc[:end]
    positions = np.flatnonzero((returns.index >= pd.Timestamp(start)) & (returns.index <= pd.Timestamp(end)))
    needed = max(settings["initialization"], settings["min_training"], window or 0)
    if not len(positions) or positions[0] < needed or settings["refit_every"] < 1:
        raise ValueError("Empty evaluation interval or inadequate prior history")
    records, diagnostics = [], []
    for ticker in returns:
        values = returns[ticker].to_numpy(dtype=float)
        ewma = ewma_path(values, settings["initialization"], settings["ewma_lambda"], settings["floor"])
        states, parameters, fit_dates = {}, {}, {}
        for step, i in enumerate(positions):
            date = returns.index[i]
            first = max(0, i-window) if window else 0
            for name, asymmetric in (("GARCH", False), ("GJR", True)):
                if step % settings["refit_every"] == 0:
                    parameters[name], states[name], meta = fit_forecast(values[first:i], asymmetric, settings["floor"])
                    fit_dates[name] = date
                    diagnostics.append({"ETF": ticker, "model": name, "target_date": str(date.date()),
                        "estimation_start": str(returns.index[first].date()),
                        "estimation_end": str(returns.index[i-1].date()), **meta})
                else:
                    states[name] = update(**parameters[name], previous_return=values[i-1],
                                          previous_variance=states[name], floor=settings["floor"])
            for name, h in {"EWMA": float(ewma[i]), **states}.items():
                records.append({"date": date, "ETF": ticker, "model": name, "variance": h,
                    "squared_return": values[i]**2, "information_end": returns.index[i-1],
                    "last_fit_target": fit_dates.get(name, pd.NaT), "variance_floor_active": h <= settings["floor"]})
    return pd.DataFrame(records), diagnostics
