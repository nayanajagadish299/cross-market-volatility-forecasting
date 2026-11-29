"""Independent formula, chronology, pairing and private synthetic integration tests."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from scipy.integrate import quad
from scipy.stats import norm,t,chi2
from arch.univariate import StudentsT

from tail_risk_extension.risk import risk_forecast,historical_risk,quantile_loss,joint_fz0
from tail_risk_extension.backtests import coverage
from tail_risk_extension.forecast import fit,forecast
from tail_risk_extension.evaluation import evaluate,bootstrap


@pytest.mark.parametrize('alpha',[.05,.01])
@pytest.mark.parametrize('nu',[None,3.,8.,100.])
def test_risk_formulas_against_integrated_tail(alpha,nu):
    h=2.25;v,e=risk_forecast(h,alpha,nu)
    if nu is None:
        expected=quad(lambda z:-1.5*z*norm.pdf(z),-np.inf,norm.ppf(alpha))[0]/alpha
    else:
        s=np.sqrt((nu-2)/nu);x=t.ppf(alpha,nu)
        expected=quad(lambda z:-1.5*s*z*t.pdf(z,nu),-np.inf,x,epsabs=1e-10)[0]/alpha
        assert float(StudentsT().ppf(alpha,[nu]))==pytest.approx(-v/1.5,rel=1e-10)
        assert s*s*t.var(nu)==pytest.approx(1)
    assert e==pytest.approx(expected,rel=1e-8)
    assert e>=v>0


def test_risk_sign_monotonicity_and_gaussian_limit():
    a,b=risk_forecast(1,.05),risk_forecast(1,.01)
    assert a[0]==pytest.approx(1.64485362695)
    assert a[1]==pytest.approx(2.0627128075)
    assert b[0]>a[0] and b[1]>a[1]
    np.testing.assert_allclose(risk_forecast(1,.05,1e7),a,rtol=1e-5)
    for nu in (0,2,np.nan):
        with pytest.raises(ValueError):risk_forecast(1,.05,nu)
    with pytest.raises(ValueError):risk_forecast(0,.05)


def test_empirical_fractional_tail_and_negative_thresholds():
    v,e=historical_risk([-10,-5,-1,1],.375)
    assert v==5 and e==pytest.approx(25/3)
    v,e=historical_risk([1,2,3,4],.25)
    assert v==-1 and e==-1  # Do not silently clamp an all-gain sample.


def test_scores_signs_ties_and_fz_expected_minimum():
    assert quantile_loss(4,2,.05)==pytest.approx(1.9)
    assert quantile_loss(2,4,.05)==pytest.approx(.1)
    assert quantile_loss(2,2,.05)==0
    v,e=risk_forecast(1,.05)
    def expected(vv,ee):
        # Analytic expectation under standard normal LOSS, independent of scoring code.
        excess=norm.pdf(vv)-vv*norm.sf(vv)
        return excess/(.05*ee)+vv/ee+np.log(ee)-1
    optimum=expected(v,e)
    for vv,ee in ((v*.9,e),(v*1.1,e),(v,e*.9),(v,e*1.1)):
        assert expected(vv,ee)>optimum
    losses=np.array([-1.,0.,1.,3.]);q=-v;es=-e;y=-losses
    reference=-1.*(y<=q)*(q-y)/(.05*es)+q/es+np.log(-es)-1
    np.testing.assert_allclose(joint_fz0(losses,v,e,.05),reference)
    with pytest.raises(ValueError):joint_fz0(1,0,1,.05)


@pytest.mark.parametrize('hits',[[0]*100,[1]*100,[0],[1]])
def test_coverage_boundary_cases(hits):
    r=coverage(hits,.05)
    assert np.isfinite(r['kupiec_lr']) and 0<=r['kupiec_p']<=1
    assert r['independence_p'] is None and r['conditional_coverage_p'] is None


def test_backtest_likelihood_manual_and_hit_count():
    hits=np.array([0,0,1,0,0,1,0,1,1,0])
    out=coverage(hits,.1)
    k=hits.sum();n=len(hits)
    expected=2*(k*np.log((k/n)/.1)+(n-k)*np.log((1-k/n)/.9))
    assert out['actual']==4 and out['expected']==1
    assert out['kupiec_lr']==pytest.approx(expected)
    counts=np.zeros((2,2),int)
    for a,b in zip(hits[:-1],hits[1:]):counts[a,b]+=1
    probs=counts[:,1]/counts.sum(axis=1)
    alternative=sum(np.log(probs[a] if b else 1-probs[a]) for a,b in zip(hits[:-1],hits[1:]))
    p=hits[1:].mean();null=sum(np.log(p if b else 1-p) for b in hits[1:])
    assert out['independence_lr']==pytest.approx(2*(alternative-null))


@pytest.fixture
def risk_config():
    c=json.loads((Path(__file__).parents[1]/'extensions/tail_risk/config.json').read_text())
    c.update(minimum_training=100,historical_window=50,refit_every=7)
    c['bootstrap'].update(block_lengths=[5,3],primary_block=5,replications=199)
    return c


def test_student_fit_validity_and_future_perturbation(returns,risk_config):
    _,h,nu,d=fit(returns.SPY.iloc[:220],True,True)
    assert h>0 and nu>2 and d['convergence_flag']==0
    cutoff=returns.index[241];changed=returns.copy();changed.loc[cutoff:]*=5
    a,_=forecast(returns,returns.index[220],returns.index[249],risk_config,180)
    b,diags=forecast(changed,returns.index[220],returns.index[249],risk_config,180)
    fields=['date','ETF','model','alpha','variance','nu','VaR','ES','information_end','last_fit_target']
    pd.testing.assert_frame_equal(a.loc[a.date<=cutoff,fields],b.loc[b.date<=cutoff,fields])
    assert all(x['n_estimation']==180 for x in diags)
    scored,summary=evaluate(a)
    assert len(a)==30*2*6*2 and summary.n.eq(30).all()
    assert np.array_equal(scored.hit,(-scored['return']>scored.VaR).astype(int))
    with pytest.raises(ValueError):evaluate(a.iloc[1:])


def test_bootstrap_equal_weight_pairing():
    x=np.random.default_rng(7).normal(size=100)
    pair=pd.DataFrame({'SPY':x,'EEM':-x})
    settings={'block_lengths':[10], 'replications':199,'seed':7,'confidence':.95}
    a=bootstrap(pair,settings);b=bootstrap(pair,settings)
    pd.testing.assert_frame_equal(a,b)
    row=a[a.estimand=='equal_weight_mean'].iloc[0]
    assert row.estimate==pytest.approx(0) and row.ci_low==pytest.approx(0) and row.ci_high==pytest.approx(0)


def test_private_end_to_end_synthetic_audit(tmp_path,returns,risk_config,monkeypatch):
    from tail_risk_extension import pipeline
    risk_config.update(start=str(returns.index[220].date()),end=str(returns.index[249].date()),windows={'expanding':None,'rolling':180})
    path=tmp_path/'config.json';path.write_text(json.dumps(risk_config))
    monkeypatch.setattr(pipeline,'load',lambda root:(None,returns,None,{'files':{}}))
    output=tmp_path/'.study-runs/synthetic-test'
    risk_config['primary_enabled']=False
    path.write_text(json.dumps(risk_config))
    pipeline.run(tmp_path,output,path,publish=False,check_baseline=False)
    record=json.loads((output/'run_manifest.json').read_text())
    assert record['status']=='passed' and record['completed_windows']==['expanding','rolling']
    assert json.loads((output/'rolling/audit.json').read_text())['status']=='passed'
    assert not pd.read_csv(output/'expanding/inference.csv').role.eq('primary').any()
    assert not (tmp_path/'results').exists()  # Synthetic outputs stay private and never become findings.
