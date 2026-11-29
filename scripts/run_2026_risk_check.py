"""Attempt an isolated real-provider 2026 check; never substitute synthetic data."""
import argparse
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of',default='2026-11-22',help='Inclusive historical cutoff, YYYY-MM-DD')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args();asof=date.fromisoformat(args.as_of)
    if asof.year!=2026 or asof>date.today():raise ValueError('Choose an elapsed date in 2026')
    output=(args.output or ROOT/'.study-runs'/('risk-2026-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))).resolve()
    if output.exists() or not output.is_relative_to(ROOT/'.study-runs'):raise ValueError('Use a new directory under .study-runs/')
    output.mkdir(parents=True);os.environ['MPLCONFIGDIR']=str(output/'.cache/matplotlib')
    from volatility_research.common import load_config,write_json
    from volatility_research.data import prepare,load
    from tail_risk_extension.pipeline import run,verify_original
    import pandas as pd
    import numpy as np
    public=ROOT/'results/extensions/tail_risk_2026';public.mkdir(parents=True,exist_ok=True)
    status={'status':'attempting','as_of_inclusive':str(asof),'started_at_utc':datetime.now(timezone.utc).isoformat(),
            'scope':'Separate retrospective 2026 vintage; all comparisons exploratory','synthetic_fallback':False}
    try:
        verify_original(ROOT,allow_missing_private=True)
        config=load_config(ROOT/'config.yaml');config['data']['end_exclusive']=str(asof+timedelta(days=1))
        # Reusing the unchanged author file is permitted; ETF observations are fetched afresh.
        raw=output/'data/raw';raw.mkdir(parents=True)
        for name in ('dowjones.txt','author_provenance.json'):
            source=ROOT/'data/raw'/name
            if source.exists():shutil.copy2(source,raw/name)
        validation=prepare(output,config)
        _,returns,_,_=load(output)
        if returns.index.max()>pd.Timestamp(asof):raise ValueError('Provider supplied observations after requested cutoff')
        targets=returns.loc['2026-01-01':str(asof)]
        if targets.empty:raise ValueError('No real 2026 observations retrieved')
        status.update(status='acquired',latest_actual_session=str(targets.index.max().date()),
                      first_actual_session=str(targets.index.min().date()),paired_2026_sessions=len(targets),
                      validation=validation)
        original=ROOT/'data/processed/returns.csv'
        if original.exists():
            old=pd.read_csv(original,index_col=0,parse_dates=True)
            overlap=returns.reindex(old.index)
            if overlap.isna().any().any():raise ValueError('Refreshed vintage lost original sessions')
            delta=(overlap-old).abs()
            status['prior_vintage_comparison']={'matched_prior_sessions':len(old),
                'return_cells_changed_above_1e_8':int((delta.to_numpy()>1e-8).sum()),
                'max_absolute_return_revision_pct_points':float(np.max(delta.to_numpy()))}
        risk=json.loads((ROOT/'extensions/tail_risk/config.json').read_text())
        risk.update(start='2026-01-01',end=str(asof),primary_enabled=False,as_of_date=str(asof),
                    primary='None: every 2026 comparison is exploratory',
                    design_status='Retrospective separate provider-vintage 2026 check')
        path=output/'risk_config.json';write_json(path,risk)
        write_json(output/'acquisition.json',status);write_json(public/'acquisition.json',status)
        run(ROOT,output/'risk_extension',path,output,check_baseline=False,protect_original=True,publication='tail_risk_2026')
        status['status']='passed'
    except Exception as exc:
        status.update(status='failed',error=f'{type(exc).__name__}: {exc}')
        if exc.__cause__:status['cause']=f'{type(exc.__cause__).__name__}: {exc.__cause__}'
        print(status['error'],flush=True)
        if 'cause' in status:print(status['cause'],flush=True)
    finally:
        status['finished_at_utc']=datetime.now(timezone.utc).isoformat()
        write_json(output/'acquisition.json',status);write_json(public/'acquisition.json',status)
    print(f'2026 status: {status["status"]}; evidence: {output}',flush=True)
    if status['status']!='passed':sys.exit(1)


if __name__=='__main__':main()
