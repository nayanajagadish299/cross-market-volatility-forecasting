"""Zero-mean Gaussian/t fits and causal one-session states on shared dates."""
import warnings
import numpy as np
import pandas as pd
from arch import arch_model
from volatility_research.common import validate_frame
from volatility_research.models import ewma_path, update, normalized_params
from .risk import risk_forecast, historical_risk


def fit(values, asymmetric=False, student=False):
    x = np.asarray(values,float)
    if len(x)<30 or not np.isfinite(x).all() or x.var()<1e-10:
        raise ValueError("Insufficient or degenerate fit input")
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        result = arch_model(x,mean="Zero",vol="GARCH",p=1,o=int(asymmetric),q=1,power=2.,
                           dist="t" if student else "normal",rescale=False).fit(
                               disp="off",show_warning=True,cov_type="robust",options={"maxiter":2000,"ftol":1e-9})
    if result.convergence_flag != 0 or not result.optimization_result.success:
        raise RuntimeError(str(result.optimization_result.message))
    p = normalized_params(result)
    nu = float(result.params["nu"]) if student else None
    if nu is not None and (not np.isfinite(nu) or nu <= 2):
        raise ValueError("Invalid fitted Student-t degrees of freedom")
    h = update(**p,previous_return=x[-1],previous_variance=float(result.conditional_volatility[-1]**2))
    package = float(result.forecast(horizon=1,reindex=False).variance.iloc[-1,0])
    np.testing.assert_allclose(h,package,rtol=1e-8,atol=1e-9)
    return p,h,nu,{"parameters":p,"nu":nu,"n_estimation":len(x),"convergence_flag":int(result.convergence_flag),
                  "optimizer_message":str(result.optimization_result.message),"log_likelihood":float(result.loglikelihood),
                  "aic":float(result.aic),"bic":float(result.bic),
                  "warnings":[f"{w.category.__name__}: {w.message}" for w in captured]}


def forecast(returns,start,end,config,window=None,failures=None):
    validate_frame(returns)
    returns = returns.loc[:end]
    positions = np.flatnonzero((returns.index>=pd.Timestamp(start)) & (returns.index<=pd.Timestamp(end)))
    needed=max(config["minimum_training"],config["ewma_initialization"],config["historical_window"],window or 0)
    if len(positions)==0 or positions[0]<needed:
        raise ValueError("Empty targets or insufficient prior history")
    rows,diagnostics=[],[]
    for etf in returns:
        values=returns[etf].to_numpy(float)
        ewma=ewma_path(values,config["ewma_initialization"],config["ewma_decay"],config["floor"])
        states,params,nus,fit_dates={},{},{},{}
        for step,i in enumerate(positions):
            date=returns.index[i]
            first=max(0,i-window) if window else 0
            for name,asymmetric,student in (("GARCH-N",False,False),("GJR-N",True,False),("GARCH-t",False,True),("GJR-t",True,True)):
                if step % config["refit_every"]==0:
                    try:
                        params[name],states[name],nus[name],meta=fit(values[first:i],asymmetric,student)
                    except Exception as exc:
                        if failures is not None:failures.append({"ETF":etf,"model":name,"target":str(date.date()),"error":f"{type(exc).__name__}: {exc}"})
                        raise
                    fit_dates[name]=date
                    diagnostics.append({"ETF":etf,"model":name,"target_date":str(date.date()),
                                        "estimation_start":str(returns.index[first].date()),"estimation_end":str(returns.index[i-1].date()),**meta})
                else:
                    states[name]=update(**params[name],previous_return=values[i-1],previous_variance=states[name],floor=config["floor"])
            for name,h in {"EWMA-N":float(ewma[i]),**states,"HS250":None}.items():
                for alpha in config["tail_probabilities"]:
                    nu=nus.get(name)
                    v,e=historical_risk(values[i-config["historical_window"]:i],alpha) if name=="HS250" else risk_forecast(h,alpha,nu)
                    rows.append({"date":date,"ETF":etf,"model":name,"alpha":alpha,"variance":h,
                                 "nu":nu,"return":values[i],"loss":-values[i],"VaR":float(v),"ES":float(e),
                                 "information_end":returns.index[i-1],"last_fit_target":fit_dates.get(name,pd.NaT),
                                 "variance_floor_active":bool(h is not None and h<=config["floor"])})
    return pd.DataFrame(rows),diagnostics
