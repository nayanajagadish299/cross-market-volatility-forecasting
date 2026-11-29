"""Loss-unit VaR/ES and strictly defined forecast scores."""
import numpy as np
from scipy.stats import norm, t


def risk_forecast(variance, alpha, nu=None):
    h = np.asarray(variance, dtype=float)
    if not 0 < alpha < .5 or not np.isfinite(h).all() or (h <= 0).any():
        raise ValueError("Require finite positive variance and 0 < alpha < .5")
    if nu is None:
        x = norm.ppf(alpha)
        var, es = -np.sqrt(h)*x, np.sqrt(h)*norm.pdf(x)/alpha
    else:
        nu = np.asarray(nu, dtype=float)
        if not np.isfinite(nu).all() or (nu <= 2).any():
            raise ValueError("Student-t nu must exceed two")
        x = t.ppf(alpha, nu)
        scale = np.sqrt((nu-2)/nu)
        var = -np.sqrt(h)*scale*x
        es = np.sqrt(h)*scale*(nu+x*x)/(nu-1)*t.pdf(x,nu)/alpha
    return var, es


def historical_risk(prior_returns, alpha):
    x = np.sort(np.asarray(prior_returns, float))
    if len(x) < 2 or not np.isfinite(x).all() or not 0 < alpha < .5:
        raise ValueError("Invalid empirical risk inputs")
    mass = len(x)*alpha
    full = int(np.floor(mass))
    fraction = mass-full
    q = x[int(np.ceil(mass))-1]
    tail = (x[:full].sum() + (fraction*x[full] if fraction > 0 else 0))/mass
    return float(-q), float(-tail)


def quantile_loss(loss, var, alpha):
    loss, var = np.broadcast_arrays(np.asarray(loss,float),np.asarray(var,float))
    if not 0 < alpha < .5 or not np.isfinite(loss).all() or not np.isfinite(var).all():
        raise ValueError("Invalid quantile-score inputs")
    error = loss-var
    return ((1-alpha)-(error < 0))*error


def joint_fz0(loss, var, es, alpha):
    loss,var,es = np.broadcast_arrays(np.asarray(loss,float),np.asarray(var,float),np.asarray(es,float))
    if not 0 < alpha < .5 or not all(np.isfinite(a).all() for a in (loss,var,es)) or (es <= 0).any() or (var <= 0).any() or (es < var-1e-10).any():
        raise ValueError("FZ0 requires finite forecasts with positive ES >= VaR")
    return np.maximum(loss-var,0)/(alpha*es)+var/es+np.log(es)-1
