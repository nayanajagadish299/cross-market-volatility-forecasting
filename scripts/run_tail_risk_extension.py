"""Explicit launcher for a new isolated tail-risk study."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import os
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    p.add_argument('--data-root',type=Path,default=ROOT,help='Validated data root; original private cache by default')
    p.add_argument('--config',type=Path,default=ROOT/'extensions/tail_risk/config.json')
    p.add_argument('--new-vintage',action='store_true',help='Use a separately validated provider vintage, without asserting equality to the original cache')
    args=p.parse_args()
    output=args.output or ROOT/'.study-runs'/('tail-risk-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
    from tail_risk_extension.pipeline import run
    run(ROOT,output,args.config,args.data_root,publish=not args.new_vintage,
        check_baseline=not args.new_vintage,protect_original=True)
    print(f'Extension completed. Private evidence: {output}',flush=True)


if __name__=='__main__':main()
