"""Variance-form GARCH/GJR, explicit states, and independent likelihood checks."""
import warnings

import numpy as np
from arch import arch_model
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch


def update(omega, alpha, beta, previous_return, previous_variance, gamma=0., mu=0., floor=1e-10):
    values = [omega, alpha, beta, gamma, mu, previous_return, previous_variance]
    if not np.isfinite(values).all() or omega <= 0 or min(alpha, beta, alpha + gamma) < -1e-9:
        raise ValueError("Invalid variance parameters")
    if alpha + beta + gamma / 2 > 1 + 1e-6 or previous_variance <= 0:
        raise ValueError("Invalid persistence or variance state")
    e = previous_return - mu
    raw = omega + (alpha + gamma * (e < 0)) * e**2 + beta * previous_variance
    if not np.isfinite(raw) or raw <= 0:
        raise ValueError("Nonpositive or nonfinite variance update")
    return max(float(raw), floor)


def ewma_path(values, initialization=60, decay=.94, floor=1e-10):
    values = np.asarray(values, dtype=float)
    if initialization < 2 or len(values) <= initialization or not 0 < decay < 1 or not np.isfinite(values).all():
        raise ValueError("Invalid EWMA inputs")
    h = np.full(len(values), np.nan)
    h[initialization] = max(float(values[:initialization].var(ddof=1)), floor)
    for i in range(initialization + 1, len(values)):
        h[i] = max(float(decay * h[i-1] + (1-decay) * values[i-1]**2), floor)
    return h


def fit_raw(values, asymmetric=False, mean="Zero", p=1, q=1, backcast=None,
            starting_values=None, tolerance=1e-9):
    values = np.asarray(values, dtype=float)
    if len(values) < 30 or not np.isfinite(values).all() or values.var() < 1e-10:
        raise ValueError("A nondegenerate finite training sample is required")
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        result = arch_model(values, mean=mean, vol="GARCH", p=p, o=int(asymmetric), q=q,
                            power=2., dist="normal", rescale=False).fit(
            disp="off", show_warning=True, cov_type="robust", backcast=backcast,
            starting_values=starting_values, options={"maxiter": 2000, "ftol": tolerance})
    messages = [f"{w.category.__name__}: {w.message}" for w in recorded]
    if result.convergence_flag != 0 or not result.optimization_result.success:
        raise RuntimeError(f"Fit failed: {result.optimization_result.message}; warnings={messages}")
    if not np.isfinite(result.params).all() or not np.isfinite(result.loglikelihood):
        raise RuntimeError("Nonfinite fit result")
    return result, messages


def normalized_params(result):
    p = result.params
    return {"omega": float(p["omega"]), "alpha": float(p["alpha[1]"]),
            "beta": float(p["beta[1]"]), "gamma": float(p.get("gamma[1]", 0.)),
            "mu": float(p.get("mu", 0.))}


def fit_forecast(values, asymmetric=False, floor=1e-10):
    result, messages = fit_raw(values, asymmetric=asymmetric, mean="Zero")
    params = normalized_params(result)
    h = update(**params, previous_return=float(values[-1]),
               previous_variance=float(result.conditional_volatility[-1]**2), floor=floor)
    package_h = float(result.forecast(horizon=1, reindex=False).variance.iloc[-1, 0])
    if not np.isclose(h, package_h, atol=1e-9, rtol=1e-8):
        raise RuntimeError("Explicit variance update differs from arch forecast")
    z = np.asarray(result.std_resid)
    metadata = {**params, "persistence": params["alpha"]+params["beta"]+params["gamma"]/2,
                "n_estimation": len(values), "convergence_flag": int(result.convergence_flag),
                "optimizer_message": str(result.optimization_result.message), "warnings": messages,
                "log_likelihood": float(result.loglikelihood),
                "residual_arch_lm_p": float(het_arch(z, nlags=10, ddof=len(result.params))[1]),
                "residual_squared_ljung_box_p": float(acorr_ljungbox(z*z, lags=[10], return_df=True).lb_pvalue.iloc[0])}
    return params, h, metadata


def independent_filter(theta, values, backcast, asymmetric=False):
    """Unbounded (interior) likelihood and analytic score; backcast held fixed.

    Parameter order: mu, omega, alpha, [gamma], beta. This deliberately independent
    implementation is used for replication auditing, not silent replacement of arch.
    """
    theta = np.asarray(theta, dtype=float)
    mu, omega, alpha = theta[:3]
    gamma, beta = (theta[3], theta[4]) if asymmetric else (0., theta[3])
    e = np.asarray(values, dtype=float) - mu
    n, k = len(e), len(theta)
    h, gradients = np.empty(n), np.zeros((n, k))
    h[0] = omega + (alpha + beta + gamma/2)*backcast
    gradients[0, 1:3] = [1., backcast]
    gradients[0, -1] = backcast
    if asymmetric:
        gradients[0, 3] = backcast/2
    for t in range(1, n):
        negative = e[t-1] < 0
        h[t] = omega + (alpha + gamma*negative)*e[t-1]**2 + beta*h[t-1]
        gradients[t] = beta*gradients[t-1]
        gradients[t, 0] -= 2*(alpha + gamma*negative)*e[t-1]
        gradients[t, 1] += 1
        gradients[t, 2] += e[t-1]**2
        gradients[t, -1] += h[t-1]
        if asymmetric:
            gradients[t, 3] += negative*e[t-1]**2
    if (h <= 0).any() or not np.isfinite(h).all():
        raise ValueError("Independent likelihood outside positive-variance region")
    losses = .5*(np.log(2*np.pi)+np.log(h)+e**2/h)
    scores = (.5*(1-e**2/h)/h)[:, None]*gradients
    scores[:, 0] -= e/h
    return h, losses, scores


def independent_covariance(theta, values, backcast, asymmetric=False):
    theta = np.asarray(theta, dtype=float)
    _, _, scores = independent_filter(theta, values, backcast, asymmetric)
    hessian = np.empty((len(theta), len(theta)))
    for j in range(len(theta)):
        step = 1e-5*max(abs(theta[j]), .1)
        plus, minus = theta.copy(), theta.copy()
        plus[j] += step
        minus[j] -= step
        hessian[:, j] = (independent_filter(plus, values, backcast, asymmetric)[2].sum(axis=0)
                         - independent_filter(minus, values, backcast, asymmetric)[2].sum(axis=0))/(2*step)
    hessian = (hessian+hessian.T)/2
    if np.linalg.eigvalsh(hessian).min() <= 0:
        raise ValueError("Independent Hessian is not positive definite")
    inv = np.linalg.inv(hessian)
    covariance = inv @ (scores.T @ scores) @ inv
    return np.sqrt(np.diag(covariance)), float(np.linalg.cond(hessian))
