import numpy as np
import pandas as pd
import pytest

from volatility_research.evaluation import evaluate, qlike
from volatility_research.inference import bootstrap
from volatility_research.forecasting import forecast
from volatility_research.reporting import render_html


def test_qlike_known_values_and_zero_outcome():
    np.testing.assert_allclose(qlike([1,2],[0,4]), [0,np.log(2)+2])
    with pytest.raises(ValueError):
        qlike([0],[1])


def test_bootstrap_preserves_market_pairing():
    x = np.random.default_rng(3).normal(size=100)
    p = pd.DataFrame({"SPY":x,"EEM":x+.25})
    a = bootstrap(p,10,399,seed=7)
    assert a == bootstrap(p,10,399,seed=7)
    assert a[2]["estimate"] == pytest.approx(.25)
    assert a[2]["ci_low"] == pytest.approx(.25)
    assert a[2]["ci_high"] == pytest.approx(.25)


def test_zero_contrast_not_rejected():
    p = pd.DataFrame({"SPY":np.arange(100.),"EEM":np.arange(100.)})
    a = bootstrap(p,10,199)[2]
    assert a["p_value"] == 1 and not a["reject_zero_by_ci"]


def test_serial_dependence_widens_block_interval():
    z = np.random.default_rng(271).normal(size=600)
    x = np.zeros(600)
    for i in range(1,600):
        x[i] = .85*x[i-1]+z[i]
    p = pd.DataFrame({"SPY":np.zeros(500),"EEM":x[100:]})
    a,b = bootstrap(p,1,999)[2],bootstrap(p,20,999)[2]
    assert b["ci_high"]-b["ci_low"] > 1.5*(a["ci_high"]-a["ci_low"])


def test_missing_etf_target_rejected(returns,settings):
    f,_ = forecast(returns,returns.index[220],returns.index[225],settings)
    f = f[~((f.ETF == "EEM") & (f.date == f.date.min()))]
    with pytest.raises(ValueError,match="paired dates"):
        evaluate(f)


def test_html_report_escape_and_figures():
    text = "# Test & report\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n![Figure](../results/a.png)\n\n<x>"
    h = render_html(text)
    assert '<table>' in h and 'src="../results/a.png"' in h
    assert '&lt;x&gt;' in h and '<x>' not in h
