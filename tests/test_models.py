import numpy as np
import pytest

from volatility_research.models import update, ewma_path, fit_raw, fit_forecast, independent_filter


def test_gjr_sign_hand_calculation():
    params = dict(omega=.1, alpha=.1, beta=.8, gamma=.2, previous_variance=1)
    assert update(**params, previous_return=2) == pytest.approx(1.3)
    assert update(**params, previous_return=-2) == pytest.approx(2.1)


def test_gamma_zero_is_symmetric_special_case():
    for r in [-2, 0, 2]:
        assert update(.1,.1,.8,r,1,gamma=0) == pytest.approx(.1+.1*r*r+.8)


def test_indicator_uses_residual_relative_to_mean():
    assert update(.1,.1,.8,1,1,gamma=.2,mu=2) == pytest.approx(1.2)


@pytest.mark.parametrize("kwargs", [{"omega": -1}, {"alpha": -.1}, {"beta": -.1},
                                    {"gamma": -.2}, {"previous_variance": 0}, {"previous_return": np.nan}])
def test_invalid_state_rejected(kwargs):
    params = dict(omega=.1, alpha=.1, beta=.8, gamma=.1, previous_return=1, previous_variance=1)
    params.update(kwargs)
    with pytest.raises(ValueError):
        update(**params)


def test_ewma_hand_path_and_initialization():
    path = ewma_path([1., -1., 2., 3.], initialization=2, decay=.5)
    assert np.isnan(path[:2]).all()
    assert path[2] == pytest.approx(2)
    assert path[3] == pytest.approx(3)
    assert ewma_path([0., 0., 0.], 2)[2] > 0


@pytest.mark.parametrize("asymmetric", [False, True])
def test_fit_validity_and_package_one_step(returns, asymmetric):
    _, h, diagnostic = fit_forecast(returns.SPY.to_numpy()[:300], asymmetric)
    assert h > 0 and diagnostic["convergence_flag"] == 0


def test_degenerate_fit_raises():
    with pytest.raises(ValueError):
        fit_raw(np.zeros(100))


@pytest.mark.parametrize("asymmetric", [False, True])
def test_independent_analytic_score_matches_finite_differences(asymmetric):
    values = np.random.default_rng(42).normal(size=120)
    theta = np.array([.04, .08, .07, .10, .80] if asymmetric else [.04, .08, .07, .80])
    _, _, scores = independent_filter(theta, values, 1., asymmetric)
    numeric = np.empty(len(theta))
    for j in range(len(theta)):
        plus, minus = theta.copy(), theta.copy()
        plus[j] += 1e-6
        minus[j] -= 1e-6
        numeric[j] = (independent_filter(plus, values, 1., asymmetric)[1].sum()-
                      independent_filter(minus, values, 1., asymmetric)[1].sum())/(2e-6)
    np.testing.assert_allclose(scores.sum(axis=0), numeric, rtol=1e-5, atol=1e-5)


def test_independent_filter_matches_package_fit(returns):
    f, _ = fit_raw(returns.SPY, asymmetric=True, mean="Constant")
    h, loss, _ = independent_filter(f.params.to_numpy(), returns.SPY, f.model._backcast, True)
    np.testing.assert_allclose(h, np.asarray(f.conditional_volatility)**2, atol=1e-9)
    assert -loss.sum() == pytest.approx(f.loglikelihood, rel=1e-10)
