import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def settings():
    return {"initialization": 60, "ewma_lambda": .94, "refit_every": 21,
            "min_training": 100, "rolling_window": 180, "floor": 1e-10}


@pytest.fixture
def returns():
    # Synthetic unit-test input only. Not an empirical fallback or provider observation.
    rng = np.random.default_rng(451)
    z = rng.normal(size=(650, 2))
    h = np.ones((650, 2))
    r = np.zeros((650, 2))
    for i in range(1, 650):
        h[i] = .08 + (.07+.10*(r[i-1] < 0))*r[i-1]**2+.80*h[i-1]
        r[i] = z[i]*np.sqrt(h[i])
    return pd.DataFrame(r[300:], columns=["SPY", "EEM"], index=pd.bdate_range("2010-01-04", periods=350))
