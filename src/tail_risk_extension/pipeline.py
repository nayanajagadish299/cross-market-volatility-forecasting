"""Separate freezes, private observations, independent audit and public summaries."""
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import hashlib
import json
import platform
import shutil
import sys

import numpy as np
import pandas as pd
from arch.univariate import Normal, StudentsT
from scipy.integrate import quad
from scipy.stats import t

from volatility_research.common import sha256, write_json, code_hash
from volatility_research.data import load, prepare
from volatility_research.common import load_config
from .forecast import forecast
from .evaluation import evaluate, inference_suite


def extension_hash():
    root=Path(__file__).parent
    return hashlib.sha256(b''.join(p.name.encode()+p.read_bytes() for p in sorted(root.glob('*.py')))).hexdigest()


def verify_original(root, allow_missing_private=False):
    manifest=json.loads((root/'results/extensions/tail_risk/baseline_manifest.json').read_text())
    checked=0
    for name,h in manifest['files'].items():
        path=root/name
        private=name.startswith(('data/raw/','data/processed/','archive/')) or Path(name).name in {
            'forecasts.csv','daily_losses.csv','paired_differences.csv','filtered_variances.csv'}
        if allow_missing_private and private and not path.exists():continue
        if sha256(root/name)!=h:raise ValueError(f'Protected original changed: {name}')
        checked+=1
    return checked


def independent_audit(f, metrics, diagnostics, returns, window, config):
    expected=returns.loc[config['start']:config['end']].index
    for (etf,model,alpha),g in f.groupby(['ETF','model','alpha']):
        pd.testing.assert_index_equal(pd.DatetimeIndex(g.date.to_numpy(),name=returns.index.name),expected)
        np.testing.assert_allclose(g['return'],returns.loc[g.date,etf],rtol=1e-12,atol=1e-12)
        previous=[returns.index[returns.index.get_loc(d)-1] for d in g.date]
        assert np.array_equal(g.information_end.to_numpy(),np.array(previous,dtype='datetime64[ns]'))
        assert np.array_equal(g.hit.to_numpy(),(-g['return'].to_numpy()>g.VaR.to_numpy()).astype(int))
        # Independent pinball expression on return quantiles, not loss-unit code.
        error=g['return'].to_numpy()+g.VaR.to_numpy()
        np.testing.assert_allclose(g.quantile_loss,(alpha-(error<0))*error,atol=1e-12)
        if model=='HS250':
            for row in g.itertuples():
                i=returns.index.get_loc(row.date);x=np.sort(returns[etf].iloc[i-config['historical_window']:i].to_numpy())
                q=np.quantile(x,alpha,method='inverted_cdf')
                weights=np.clip(len(x)*alpha-np.arange(len(x)),0,1)
                np.testing.assert_allclose([row.VaR,row.ES],[-q,-weights.dot(x)/(len(x)*alpha)],atol=1e-12)
        else:
            for nu,part in g.groupby('nu',dropna=False):
                distribution=Normal() if pd.isna(nu) else StudentsT()
                parameters=None if pd.isna(nu) else [nu]
                q=float(distribution.ppf(alpha,parameters))
                if pd.notna(nu) and nu>150:
                    # arch's raw gamma ratio overflows near its upper nu bound.
                    # An independently integrated tail remains stable there.
                    scale=np.sqrt((nu-2)/nu)
                    tail=quad(lambda z:z*t.pdf(z,nu),-np.inf,q/scale,epsabs=1e-11)[0]*scale
                else:
                    tail=float(distribution.partial_moment(1,q,parameters))
                np.testing.assert_allclose(part.VaR,-np.sqrt(part.variance)*q,rtol=1e-10,atol=1e-10)
                np.testing.assert_allclose(part.ES,-np.sqrt(part.variance)*tail/alpha,rtol=1e-10,atol=1e-10)
        valid=g.fz0.notna()
        if valid.any():
            part=g[valid];q=-part.VaR.to_numpy();e=-part.ES.to_numpy();y=part['return'].to_numpy()
            score=-1.*(y<=q)*(q-y)/(alpha*e)+q/e+np.log(-e)-1
            np.testing.assert_allclose(part.fz0,score,rtol=1e-10,atol=1e-10)
        if model not in ('HS250','EWMA-N'):
            fits={pd.Timestamp(d['target_date']):d for d in diagnostics if d['ETF']==etf and d['model']==model}
            state=None;last=None
            for row in g.itertuples():
                if row.date in fits:
                    last=fits[row.date];i=returns.index.get_loc(row.date)
                    assert last['n_estimation']==(min(i,window) if window else i)
                    assert pd.Timestamp(last['estimation_end'])==row.information_end
                else:
                    p=last['parameters'];r=returns.loc[row.information_end,etf]
                    predicted=p['omega']+(p['alpha']+p['gamma']*(r<0))*r*r+p['beta']*state
                    np.testing.assert_allclose(row.variance,predicted,rtol=1e-10,atol=1e-10)
                assert pd.isna(row.nu) if last['nu'] is None else np.isclose(row.nu,last['nu'])
                state=row.variance
    rebuilt=f.copy();rebuilt['hit']=(-rebuilt['return']>rebuilt.VaR).astype(int)
    # Re-evaluation checks summaries and the backtest fields from saved predictions.
    _,again=evaluate(rebuilt)
    pd.testing.assert_frame_equal(metrics,again,check_dtype=False,rtol=1e-9,atol=1e-10)
    return {'status':'passed','dates_per_etf':len(expected),'risk_forecast_rows':len(f),'successful_refits':len(diagnostics),
            'refits_with_warnings':sum(bool(d['warnings']) for d in diagnostics),
            'variance_floor_activations':int(f.variance_floor_active.sum()),
            'undefined_fz0':int(f.fz0.isna().sum()),
            'checks':['saved targets and prior dates','complete paired models','independent return-sign quantile score',
                      'arch quantiles and partial moments; quadrature for nu>150','empirical quantile integration','return-sign FZ0',
                      'training lengths and refit parameters','daily variance recursion','coverage and summary read-back']}


def run(root,output,config_path=None,data_root=None,publish=True,check_baseline=True,
        publication='tail_risk',protect_original=None):
    root,output=Path(root).resolve(),Path(output).resolve()
    if output.exists():raise FileExistsError('Use a new output directory; previous evidence is preserved')
    if not output.is_relative_to(root/'.study-runs'):raise ValueError('Detailed extension outputs must stay under ignored .study-runs/')
    config_path=Path(config_path or root/'extensions/tail_risk/config.json')
    config=json.loads(config_path.read_text());data_root=Path(data_root or root)
    _,returns,_,summary=load(data_root)
    if publication not in ('tail_risk','tail_risk_2026'):raise ValueError('Unknown publication folder')
    if protect_original is None:protect_original=check_baseline
    if protect_original:verify_original(root,allow_missing_private=not check_baseline)
    public_root=root/'results/extensions'/publication
    output.mkdir(parents=True)
    record={'status':'running','started_at_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
            'versions':{p:version(p) for p in ('arch','numpy','pandas','scipy','statsmodels')},
            'baseline_source_sha256':code_hash(),'extension_source_sha256':extension_hash(),
            'configuration_sha256':sha256(config_path),'data_files':summary['files'],'configuration':config,'completed_windows':[],
            'gaussian_baseline_match_requested':check_baseline}
    write_json(output/'frozen_extension.json',record)
    shutil.copy2(config_path,output/'config.json')
    failures=[]
    try:
        for spec,window in config['windows'].items():
            print(f'Extension: {spec} {config["start"]} to {config["end"]}',flush=True)
            folder=output/spec;folder.mkdir()
            raw,diagnostics=forecast(returns,config['start'],config['end'],config,window,failures)
            scored,metrics=evaluate(raw)
            scored.to_csv(folder/'risk_predictions.csv',index=False,float_format='%.15g')
            write_json(folder/'fit_diagnostics.json',diagnostics)
            metrics.to_csv(folder/'summary.csv',index=False,float_format='%.15g')
            inference=inference_suite(scored,config['bootstrap'])
            inference['role']=np.where((inference.comparison=='GJR-t minus GJR-N')&(inference.metric=='quantile_loss')&
                (inference.alpha==.05)&(inference.estimand=='equal_weight_mean')&(inference.block_length==config['bootstrap']['primary_block'])&(spec=='expanding')&config.get('primary_enabled',True),
                'primary','exploratory/sensitivity')
            inference.to_csv(folder/'inference.csv',index=False,float_format='%.15g')
            saved=pd.read_csv(folder/'risk_predictions.csv',parse_dates=['date','information_end','last_fit_target'])
            saved_metrics=pd.read_csv(folder/'summary.csv')
            audit=independent_audit(saved,saved_metrics,diagnostics,returns,window,config)
            write_json(folder/'audit.json',audit)
            if check_baseline:
                baseline=pd.read_csv(root/f'results/test/{spec}/performance.csv')
                for row in baseline.itertuples():
                    g=saved_metrics[(saved_metrics.ETF==row.ETF)&(saved_metrics.model==row.model+'-N')&(saved_metrics.alpha==.05)]
                    np.testing.assert_allclose(g.mean_qlike.iloc[0],row.mean_qlike,rtol=1e-9,atol=1e-10)
                old=pd.read_csv(root/f'results/test/{spec}/forecasts.csv',parse_dates=['date'])
                new=saved[(saved.alpha==.05)&saved.model.isin(['EWMA-N','GARCH-N','GJR-N'])].copy()
                new['model']=new.model.str.replace('-N','',regex=False)
                keys=['date','ETF','model'];old=old.sort_values(keys);new=new.sort_values(keys)
                pd.testing.assert_frame_equal(old[keys].reset_index(drop=True),new[keys].reset_index(drop=True))
                np.testing.assert_allclose(old.variance,new.variance,rtol=1e-9,atol=1e-10)
                audit['original_gaussian_forecast_rows_matched']=len(new)
                write_json(folder/'audit.json',audit)
            if publish:
                public=public_root/spec;public.mkdir(parents=True,exist_ok=True)
                for name in ('summary.csv','inference.csv','audit.json'):shutil.copy2(folder/name,public/name)
                student=[d for d in diagnostics if d['nu'] is not None]
                write_json(public/'fit_summary.json',{'fits':len(diagnostics),'student_fits':len(student),
                    'nu_min':min(d['nu'] for d in student),'nu_max':max(d['nu'] for d in student),
                    'warnings':sum(bool(d['warnings']) for d in diagnostics),'failed_fits':len(failures)})
            record['completed_windows'].append(spec)
        if protect_original:record['protected_baseline_files_verified']=verify_original(root,allow_missing_private=not check_baseline)
        record['status']='passed'
    except Exception as exc:
        record.update(status='failed',error=f'{type(exc).__name__}: {exc}')
        raise
    finally:
        record['finished_at_utc']=datetime.now(timezone.utc).isoformat()
        record['failures']=failures
        write_json(output/'run_manifest.json',record)
        if publish:write_json(public_root/'run_manifest.json',record)
    return output
