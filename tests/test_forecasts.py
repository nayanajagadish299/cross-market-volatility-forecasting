import pandas as pd
import pytest

from volatility_research.forecasting import forecast
from volatility_research.evaluation import evaluate
from volatility_research.inference import suite


def test_target_dates_and_rolling_history(returns, settings):
    f, d = forecast(returns, returns.index[220], returns.index[249], settings, window=180)
    assert len(f) == 30*2*3
    assert (f.information_end < f.date).all() and (f.variance > 0).all()
    assert all(r["n_estimation"] == 180 for r in d)
    assert all(pd.Timestamp(r["estimation_end"]) < pd.Timestamp(r["target_date"]) for r in d)


def test_target_and_future_perturbation_at_refit(returns, settings):
    cutoff = returns.index[241]
    changed = returns.copy()
    changed.loc[cutoff:] *= 5
    a, _ = forecast(returns, returns.index[220], returns.index[260], settings)
    b, _ = forecast(changed, returns.index[220], returns.index[260], settings)
    columns = ["date", "ETF", "model", "variance", "information_end", "last_fit_target"]
    pd.testing.assert_frame_equal(a.loc[a.date <= cutoff, columns], b.loc[b.date <= cutoff, columns])


def test_gjr_state_between_refits(returns, settings):
    f, d = forecast(returns, returns.index[220], returns.index[222], settings)
    g = f[(f.ETF == "SPY") & (f.model == "GJR")].reset_index(drop=True)
    p = next(r for r in d if r["ETF"] == "SPY" and r["model"] == "GJR")
    r = returns.SPY.iloc[220]
    expected = p["omega"]+(p["alpha"]+p["gamma"]*(r < 0))*r*r+p["beta"]*g.variance.iloc[0]
    assert g.variance.iloc[1] == pytest.approx(expected)


def test_insufficient_history_rejected(returns, settings):
    with pytest.raises(ValueError):
        forecast(returns, returns.index[80], returns.index[100], settings)


def test_forecast_loss_inference_pipeline_reproducibility(returns, settings):
    f1, _ = forecast(returns, returns.index[220], returns.index[249], settings)
    f2, _ = forecast(returns, returns.index[220], returns.index[249], settings)
    pd.testing.assert_frame_equal(f1, f2)
    _, performance, differences = evaluate(f1)
    b = {"block_lengths":[5,3], "replications":199, "confidence":.95, "seed":7}
    pd.testing.assert_frame_equal(suite(differences,b), suite(differences,b))
    assert performance.n.eq(30).all()
