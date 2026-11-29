"""Paired losses, coverage summaries and fixed dependent uncertainty."""
import numpy as np
import pandas as pd
from .risk import quantile_loss, joint_fz0
from .backtests import coverage

MODELS={"EWMA-N","GARCH-N","GJR-N","GARCH-t","GJR-t","HS250"}


def evaluate(predictions):
    f=predictions.copy()
    if f.empty or f.duplicated(["date","ETF","model","alpha"]).any():
        raise ValueError("Duplicate/empty predictions")
    if not f.groupby(["date","ETF","alpha"]).model.agg(set).map(lambda s:s==MODELS).all():
        raise ValueError("Missing model/date pairs")
    if not f.groupby(["date","alpha"]).ETF.agg(set).map(lambda s:s=={"SPY","EEM"}).all():
        raise ValueError("Missing ETF/date pairs")
    if not f.groupby(["date","ETF"]).apply(lambda g:g['return'].nunique(),include_groups=False).eq(1).all():
        raise ValueError("Inconsistent shared targets")
    if (f.ES<f.VaR-1e-9).any():raise ValueError("ES below VaR")
    f["hit"]=(f.loss>f.VaR).astype(int)
    f["quantile_loss"]=[float(quantile_loss(r.loss,r.VaR,r.alpha)) for r in f.itertuples()]
    f["fz0"]=np.nan
    valid=(f.ES>0)&(f.VaR>0)
    for alpha,g in f[valid].groupby("alpha"):
        f.loc[g.index,"fz0"]=joint_fz0(g.loss,g.VaR,g.ES,alpha)
    f["qlike"]=np.nan
    mask=f.variance.notna()
    if (f.loc[mask,"variance"]<=0).any():raise ValueError("Nonpositive saved variance")
    f.loc[mask,"qlike"]=np.log(f.loc[mask,"variance"])+f.loc[mask,"return"]**2/f.loc[mask,"variance"]
    metrics=[]
    for (etf,model,alpha),g in f.groupby(["ETF","model","alpha"]):
        ordered=g.sort_values("date")
        row={"ETF":etf,"model":model,"alpha":alpha,**coverage(ordered.hit,alpha),
             "mean_quantile_loss":float(g.quantile_loss.mean()),"mean_fz0":float(g.fz0.mean()) if g.fz0.notna().all() else None,
             "undefined_fz0":int(g.fz0.isna().sum()),"mean_VaR":float(g.VaR.mean()),"mean_ES":float(g.ES.mean()),
             "mean_qlike":float(g.qlike.mean()) if model!="HS250" else None,
             "variance_rmse":float(np.sqrt(np.mean((g.variance-g['return']**2)**2))) if model!="HS250" else None}
        metrics.append(row)
    return f,pd.DataFrame(metrics)


def paired_scores(scored, model, metric, alpha):
    base=model.replace('-t','-N')
    g=scored[(scored.alpha==alpha)&scored.model.isin([model,base])]
    p=g.pivot(index="date",columns=["ETF","model"],values=metric).sort_index()
    expected={(etf,m) for etf in ("SPY","EEM") for m in (model,base)}
    if set(p.columns)!=expected or p.isna().any().any():raise ValueError("Unpaired or undefined score comparison")
    return pd.DataFrame({etf:p[(etf,model)]-p[(etf,base)] for etf in ("SPY","EEM")})


def bootstrap(paired, settings):
    x=paired[["SPY","EEM"]].to_numpy(float);n=len(x)
    if n<3 or not np.isfinite(x).all() or paired.index.has_duplicates or not paired.index.is_monotonic_increasing:
        raise ValueError("Invalid paired bootstrap input")
    result=[]
    for length in settings["block_lengths"]:
        if not 1<=length<n:raise ValueError("Block length outside sample")
        rng=np.random.default_rng(settings["seed"]);b=settings["replications"]
        draws=np.empty((b,3))
        for i in range(b):
            starts=rng.integers(0,n,size=int(np.ceil(n/length)))
            indexes=((starts[:,None]+np.arange(length))%n).ravel()[:n]
            m=x[indexes].mean(axis=0);draws[i]=[m[0],m[1],m.mean()]
        point=np.r_[x.mean(axis=0),x.mean()]
        tail=(1-settings["confidence"])/2
        for j,label in enumerate(("SPY","EEM","equal_weight_mean")):
            lo,hi=np.quantile(draws[:,j],[tail,1-tail]);centered=draws[:,j]-point[j]
            p=min(1.,2*min((1+(centered>=point[j]).sum())/(b+1),(1+(centered<=point[j]).sum())/(b+1)))
            low,high=2*point[j]-hi,2*point[j]-lo
            result.append({"estimand":label,"estimate":float(point[j]),"ci_low":float(low),"ci_high":float(high),
                           "p_value":float(p),"n":n,"block_length":length,"replications":b,"seed":settings["seed"],
                           "reject_zero_by_ci":bool(low>0 or high<0)})
    return pd.DataFrame(result)


def inference_suite(scored,settings):
    pieces=[]
    for model in ("GJR-t","GARCH-t"):
        for metric,alpha in (("quantile_loss",.05),("quantile_loss",.01),("fz0",.05),("fz0",.01),("qlike",.05)):
            paired=paired_scores(scored,model,metric,alpha)
            out=bootstrap(paired,settings)
            out["comparison"]=model+" minus "+model.replace('-t','-N');out["metric"]=metric;out["alpha"]=alpha
            pieces.append(out)
    return pd.concat(pieces,ignore_index=True)
