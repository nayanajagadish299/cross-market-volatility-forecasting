"""Build the version-3 report and figures from executed, audited extension artifacts."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from volatility_research.reporting import table,render_html
from volatility_research.common import write_json,sha256
from tail_risk_extension.pipeline import verify_original,extension_hash

PUBLIC=ROOT/'results/extensions/tail_risk'


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def inference(folder,spec='expanding'):
    return pd.read_csv(folder/spec/'inference.csv')


def select(frame,metric='quantile_loss',alpha=.05,block=20):
    return frame[(frame.comparison=='GJR-t minus GJR-N')&(frame.metric==metric)&
                 (frame.alpha==alpha)&(frame.estimand=='equal_weight_mean')&(frame.block_length==block)].iloc[0]


def description(row):
    return f'{row.estimate:+.9f}; 95% basic CI [{row.ci_low:.9f}, {row.ci_high:.9f}]; p = {row.p_value:.4f}'


def figures(run):
    folder=PUBLIC/'figures';folder.mkdir(exist_ok=True)
    f=pd.read_csv(run/'expanding/risk_predictions.csv',parse_dates=['date'])
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True)
    for i,etf in enumerate(['SPY','EEM']):
        for j,alpha in enumerate([.05,.01]):
            ax=axes[i,j];g=f[(f.ETF==etf)&(f.alpha==alpha)]
            actual=g[g.model=='GJR-t'];ax.plot(actual.date,actual.loss,color='#b5bec7',lw=.6,label='Observed loss = -return')
            for model,color in [('GJR-N','#2676a6'),('GJR-t','#c26529')]:
                p=g[g.model==model];ax.plot(p.date,p.VaR,color=color,lw=1,label=model+' VaR')
            hits=actual[actual.hit==1];ax.scatter(hits.date,hits.loss,s=12,marker='x',color='#a02c37',label='GJR-t exceptions',zorder=3)
            ax.set(title=f'{etf}, {1-alpha:.0%} VaR',ylabel='Percentage points');ax.grid(alpha=.15)
    axes[0,0].legend(ncol=2,fontsize=7);fig.suptitle('Prior-information risks and exception timelines, expanding window, 2022–2025')
    axes[0,0].set_xlim(f.date.min(),f.date.max())
    for ax in axes[-1]:
        locator=mdates.AutoDateLocator(minticks=3,maxticks=5)
        ax.xaxis.set_major_locator(locator);ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    fig.tight_layout();fig.savefig(folder/'risk_paths.png');plt.close(fig)
    summary=pd.read_csv(PUBLIC/'expanding/summary.csv')
    models=['EWMA-N','GARCH-N','GJR-N','GARCH-t','GJR-t','HS250']
    fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True)
    for i,etf in enumerate(['SPY','EEM']):
        for j,alpha in enumerate([.05,.01]):
            ax=axes[i,j];g=summary[(summary.ETF==etf)&(summary.alpha==alpha)].set_index('model').loc[models]
            ax.bar(models,g.exception_rate*100,color=['#97aebd','#508aa8','#2676a6','#cfac80','#c26529','#7e8e63'])
            ax.axhline(alpha*100,color='#a02c37',ls='--',label='Nominal exception rate')
            ax.set(title=f'{etf}: {1-alpha:.0%} VaR',ylabel='Exceptions (%)');ax.tick_params(axis='x',rotation=25)
    axes[0,0].legend(fontsize=8);fig.suptitle('Coverage is a diagnostic, not a model-selection rule')
    fig.tight_layout();fig.savefig(folder/'coverage.png');plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,7))
    for ax,metric,label in zip(axes,['quantile_loss','fz0'],['VaR quantile loss','Joint VaR/ES FZ0 score']):
        rows=[]
        for spec in ['expanding','rolling']:
            g=inference(PUBLIC,spec)
            for model in ['GJR-t minus GJR-N','GARCH-t minus GARCH-N']:
                for alpha in [.05,.01]:
                    r=g[(g.comparison==model)&(g.metric==metric)&(g.alpha==alpha)&(g.block_length==20)&(g.estimand=='equal_weight_mean')].iloc[0]
                    rows.append((f'{spec[:3]} {model.split(" minus")[0]} {1-alpha:.0%}',r))
        for y,(name,r) in enumerate(rows):
            color='#c26529' if r.role=='primary' else '#2676a6'
            ax.plot([r.ci_low,r.ci_high],[y,y],color=color,lw=2);ax.plot(r.estimate,y,'o',color=color)
        ax.set_yticks(range(len(rows)),[x[0] for x in rows]);ax.invert_yaxis();ax.axvline(0,color='#777',lw=.8)
        ax.set(title=label,xlabel='Student-t minus Normal: negative favors t');ax.grid(axis='x',alpha=.15)
        ax.locator_params(axis='x',nbins=5)
    fig.suptitle('Equal-weight SPY/EEM score differences: 95% paired block intervals (length 20)')
    fig.tight_layout();fig.savefig(folder/'score_differences.png');plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path,required=True)
    args=parser.parse_args();run=args.run.resolve();record=read(run/'run_manifest.json')
    if record['status']!='passed' or record['extension_source_sha256']!=extension_hash():raise ValueError('Missing passing run or source changed after execution')
    if record['configuration_sha256']!=sha256(ROOT/'extensions/tail_risk/config.json'):raise ValueError('Extension configuration changed after execution')
    protected=verify_original(ROOT)
    for spec in ['expanding','rolling']:
        if read(run/spec/'audit.json')['status']!='passed':raise ValueError('Audit not passed')
        for name in ['summary.csv','inference.csv','audit.json']:
            if sha256(run/spec/name)!=sha256(PUBLIC/spec/name):raise ValueError('Private/public artifacts differ')
    suite=ET.parse(ROOT/'.study-runs/tail-extension-tests.xml').getroot().find('testsuite')
    if int(suite.attrib['failures']) or int(suite.attrib['errors']):raise ValueError('Tests have not passed')
    shutil.copy2(ROOT/'.study-runs/tail-extension-tests.xml',PUBLIC/'tests.xml')
    baseline=read(ROOT/'.study-runs/tail-risk-baseline-20261122/results/audit.json')
    if baseline['status']!='passed':raise ValueError('Original replay has not passed')
    figures(run)
    tail_rows=[]
    for spec in ['expanding','rolling']:
        predictions=pd.read_csv(run/spec/'risk_predictions.csv')
        for (etf,model,alpha),g in predictions.groupby(['ETF','model','alpha']):
            hit=g[g.hit==1]
            tail_rows.append({'window':spec,'ETF':etf,'model':model,'alpha':alpha,'exceptions':len(hit),
                'mean_exception_loss':float(hit.loss.mean()) if len(hit) else None,
                'mean_ES_on_exception_dates':float(hit.ES.mean()) if len(hit) else None,
                'mean_excess_over_VaR':float((hit.loss-hit.VaR).mean()) if len(hit) else None,
                'maximum_excess_over_VaR':float((hit.loss-hit.VaR).max()) if len(hit) else None})
    tail_diagnostics=pd.DataFrame(tail_rows)
    tail_diagnostics.to_csv(PUBLIC/'tail_diagnostics.csv',index=False,float_format='%.15g')
    primary=select(inference(PUBLIC));rolling=select(inference(PUBLIC,'rolling'))
    decision=('supports a lower average loss for Student-t GJR' if primary.ci_high<0 else
              'supports a higher average loss for Student-t GJR' if primary.ci_low>0 else
              'does not establish a difference in average loss between Student-t and Normal GJR')
    sensitivities=[]
    for spec in ['expanding','rolling']:
        for block in [20,10,40]:
            r=select(inference(PUBLIC,spec),block=block)
            sensitivities.append({'Window':spec,'Block':block,'Estimate':r.estimate,'95% low':r.ci_low,'95% high':r.ci_high,'p':r.p_value,'Role':r.role})
    audits={spec:read(PUBLIC/spec/'audit.json') for spec in ['expanding','rolling']}
    fits={spec:read(PUBLIC/spec/'fit_summary.json') for spec in ['expanding','rolling']}
    summary={'status':'passed','primary':primary.to_dict(),'rolling_sensitivity':rolling.to_dict(),'decision':decision,
             'tests_passed':int(suite.attrib['tests']),'protected_original_files':protected,
             'core_risk_forecast_rows':sum(a['risk_forecast_rows'] for a in audits.values()),
             'core_successful_refits':sum(a['successful_refits'] for a in audits.values()),
             'extension_source_sha256':record['extension_source_sha256'],'baseline_replay_audit':'passed'}
    text=f'''# From Volatility Asymmetry to Forecast Accuracy: Student-t and Tail Risk

Version 3, 22 November 2026. Consolidated reader report: the new risk extension is followed by the preserved historical study. The [version-2 historical report](research_report_v2.html) and original frozen artifacts remain unchanged. No new volatility model, untouched holdout, or formal ES coverage backtest is claimed.

## Extension abstract and conclusion

We extend the SPY/EEM walk-forward study with unit-variance Student-t GARCH/GJR innovations, 95% and 99% one-day Value-at-Risk (VaR) and Expected Shortfall (ES), empirical historical simulation, coverage diagnostics, and joint VaR/ES scoring. The single designated primary comparison is Student-t minus Normal GJR 95% VaR quantile loss, averaged equally across SPY and EEM with expanding estimation history. On 1,003 matched 2022–2025 sessions, the effect is **{description(primary)}**. The primary analysis **{decision}**. The rolling estimate is {description(rolling)}. A small positive primary estimate means slightly higher observed loss for t, not evidence that Normal is universally better. An interval containing zero does not establish equivalence.

The extension adds practical risk-evaluation and reproducibility work. It does not rescue the original inconclusive cross-market hypothesis. That separate original contrast remains 0.020593, 95% interval [-0.011532, 0.052791], p=0.2052. Exact numerical replication of every selected original-paper estimate remains partial. Both historical designs are exploratory because their periods were already available and original outcomes had been inspected.

## Data, chronology and comparison design

The core analysis reuses the exact original real-provider cache: 4,024 matched SPY/EEM adjusted-close price rows and 4,023 percentage log returns from 2010–2025. Targets are the same 1,003 sessions per ETF in 2022–2025. No return filling, calendar intersection, or synthetic substitution is used. Returns r=100*log(P_t/P_previous) are percentage points; variance h is percentage-points squared; loss L=-r. Adjusted prices are total-return proxies and can be revised by the provider.

All estimated models have zero conditional mean, power-2 variance recursion, and identical optimizer settings. Gaussian GARCH/GJR and their t counterparts refit every 21 target sessions, using strictly preceding returns; variance states update daily between refits. Expanding histories are primary and 1,260-prior-session rolling histories are a sensitivity. EWMA-N uses decay .94 and the original 60-return initialization. HS250 uses exactly 250 preceding returns for both specifications, making it a common empirical benchmark. Forecast dates, outcomes and scoring rules are paired. The Student-t distribution parameter is learned jointly with variance parameters at each refit and held fixed between refits. No full-sample degrees-of-freedom estimate enters a past prediction.

The design record is [EXTENSION_PROTOCOL.md](../docs/EXTENSION_PROTOCOL.md), written before scoring this extension. It is a retrospective local protocol, not a prospective preregistration. New methods live in `src/tail_risk_extension/`; the original `src/volatility_research/` bytes are unchanged. EWMA has a Normal innovation mapping here, so it is not distribution-free. HS is distribution-free with respect to a parametric family but depends on its short empirical window.

## Distribution and risk formulas

GARCH uses h_t=omega+alpha*r_previous²+beta*h_previous. GJR adds gamma*I(r_previous<0)*r_previous². A conditional return is r_t=sqrt(h_t)*z_t. In the t models, z=sqrt((nu-2)/nu)*T_nu with nu>2, so Var(z)=1. Using an ordinary unscaled t would multiply the intended variance by nu/(nu-2). The models are symmetric in their standardized innovations; GJR asymmetry enters the variance response. Finite variance does not imply a finite fourth moment when nu<=4.

For tail probability a=.05 or .01, let x be the ordinary t_nu lower quantile and s=sqrt((nu-2)/nu). Then VaR=-sqrt(h)*s*x, and ES=sqrt(h)*s*(nu+x²)/(nu-1)*t_nu.pdf(x)/a. For Normal innovations, VaR=-sqrt(h)*Phi_inverse(a), and ES=sqrt(h)*phi(Phi_inverse(a))/a. VaR is a loss threshold with nominal exception probability a; it is not a maximum possible loss. ES averages losses in the worst a fraction of the predictive distribution. Heavy tails do not guarantee a higher 95% standardized quantile or better forecasts.

HS250 uses the inverse empirical CDF quantile. Its ES integrates that step quantile over [0,a], with fractional weight at the boundary when 250*a is not an integer. It does not simply round the tail count. Negative empirical loss thresholds are retained; they are not clamped to zero.

## Scores, backtests and uncertainty

An exception is the strict event L>VaR. Quantile loss is (1-a-I[L<VaR])*(L-VaR); smaller is better, and ties contribute zero. The designated primary effect is mean_t[0.5*(d_SPY,t+d_EEM,t)] for d=t-GJR loss minus Normal-GJR loss. This is an equal-weight mean, **not** the original EEM-minus-SPY cross-market contrast and **not** a tradable portfolio backtest.

The joint score is FZ0=max(L-VaR,0)/(a*ES)+VaR/ES+log(ES)-1. We use it on the conventional positive-loss-threshold/positive-ES domain, with ES>=VaR. It is a proper joint VaR/ES scoring rule in this domain; absolute score zero is not a calibration target. Undefined values are counted and an incomplete group mean is withheld. All empirical groups in the core run have complete FZ0 values. Joint scoring compares forecast quality; it is **not** a formal ES coverage test. No Acerbi–Szekely test or regulatory certification is implemented.

Kupiec LR compares the observed hit frequency with a using a chi-square(1) reference. Christoffersen LR independence compares an IID hit sequence with a first-order two-state Markov alternative; conditional coverage adds the UC and independence LRs and uses chi-square(2). Transition counts n00,n01,n10,n11 are saved. The exact binomial coverage p-value additionally assumes IID Bernoulli hits. Zero/all-hit likelihoods use their mathematical limits; independence and conditional coverage are null with a reason if transitions from both states cannot be identified. Small counts can make asymptotic references unreliable. At 99% on 1,003 days only 10.03 hits are expected. These p-values are exploratory, unadjusted diagnostics, not model-ranking scores or evidence of validity when large.

Uncertainty for paired score differences uses circular moving blocks shared across both markets: lengths 20 (main), 10 and 40; 9,999 draws; seed 20261122; basic 95% intervals and centered two-sided p-values with a plus-one correction. Whole daily pairs remain together and blocks preserve some serial dependence. Validity still needs sufficiently stable, weakly dependent loss differences; it is not a finite-sample guarantee. The exact primary model/score/level/window/weight/block choice is designated once. Every other comparison, including market-specific results and 2026, is exploratory; secondary p-values are not multiplicity-adjusted and cannot be promoted into a new primary success.

## Primary result and fixed sensitivities

{table(pd.DataFrame(sensitivities))}

All fixed primary-effect intervals include zero. The sign changes under rolling estimation, which further limits a broad superiority claim. Negative differences favor t; differences are score units, not returns or money earned.

![Daily loss and 95%/99% VaR forecasts; GJR-t exceptions are marked and only prior information enters each threshold](../results/extensions/tail_risk/figures/risk_paths.png)

![Observed exception rates against their nominal targets; a large diagnostic p-value does not certify calibration](../results/extensions/tail_risk/figures/coverage.png)

## Full score and coverage summaries
'''
    for spec in ['expanding','rolling']:
        metrics=pd.read_csv(PUBLIC/spec/'summary.csv');metrics['VaR level']=((1-metrics.alpha)*100).round().astype(int).astype(str)+'%'
        columns=['ETF','model','VaR level','mean_quantile_loss','mean_fz0','mean_VaR','mean_ES','mean_qlike','variance_rmse']
        text+=f'\n### {spec.title()} score table\n\n'+table(metrics[columns])+'\n'
        coverage=['ETF','model','VaR level','n','actual','expected','exception_rate','kupiec_p','exact_binomial_p_iid','independence_p','conditional_coverage_p']
        text+=f'\n### {spec.title()} coverage diagnostics\n\n'+table(metrics[coverage])+'\n'
        secondary=inference(PUBLIC,spec);secondary=secondary[(secondary.estimand=='equal_weight_mean')&(secondary.block_length==20)]
        text+=f'\n### {spec.title()} paired equal-weight comparisons\n\n'+table(secondary[['comparison','metric','alpha','estimate','ci_low','ci_high','p_value','role']])+'\n'
        text+=f'\nFull LR statistics, transitions, status flags and model/market/block sensitivities: [summary CSV](../results/extensions/tail_risk/{spec}/summary.csv), [inference CSV](../results/extensions/tail_risk/{spec}/inference.csv). QLIKE and variance RMSE repeat across tail levels because the variance forecast is the same. HS has no variance/QLIKE forecast in this design; blank entries are not zeros.\n'
    descriptive=tail_diagnostics[(tail_diagnostics.window=='expanding')&tail_diagnostics.model.isin(['GJR-N','GJR-t'])]
    text+='\n### Descriptive tail severity on exception dates\n\n'+table(descriptive)+'\n\nThese means condition on each model’s own realized VaR exceptions, so the selected dates differ by model. They are descriptive magnitudes, not unbiased ES-calibration statistics or a formal ES backtest. The [full descriptive table](../results/extensions/tail_risk/tail_diagnostics.csv) includes every core model and window; zero-exception groups would have undefined conditional means rather than fabricated zeros.\n'
    text+='\n![Paired score effects and fixed uncertainty intervals; the orange point is the sole designated primary comparison](../results/extensions/tail_risk/figures/score_differences.png)\n'
    acquisition=read(ROOT/'results/extensions/tail_risk_2026/acquisition.json')
    summary['2026']=acquisition
    text+='\n## Separate 2026 check and provider-vintage caveat\n\n'
    if acquisition['status']=='passed':
        folder=ROOT/'results/extensions/tail_risk_2026';r26=select(inference(folder));r26rolling=select(inference(folder,'rolling'))
        revision=acquisition['prior_vintage_comparison']
        text+=f'''Public acquisition succeeded for {acquisition['paired_2026_sessions']} paired sessions from {acquisition['first_actual_session']} through **{acquisition['latest_actual_session']}**, as of {acquisition['as_of_inclusive']}. Both estimation windows and their independent saved-artifact audits passed. This is an additional historical period on a newly retrieved provider vintage, not an untouched prospective test. All 2026 comparisons are labeled exploratory; the 21-target refit schedule restarts in 2026.

The analogous expanding 95% VaR effect is {description(r26)}. The rolling counterpart is {description(r26rolling)}. With only {acquisition['paired_2026_sessions']*.01:.2f} expected 99% hits per model/market, tail-test power is especially limited.

The refreshed extract changes {revision['return_cells_changed_above_1e_8']:,} prior SPY/EEM return cells by more than 1e-8 percentage points, with maximum absolute difference {revision['max_absolute_return_revision_pct_points']:.9f} percentage points across {revision['matched_prior_sessions']:,} matched original sessions. These small provider-vintage changes are recorded, and the original cache and historical results are preserved. Do not append 2026 rows to the original frozen study or claim identical input bytes.

{table(pd.DataFrame([dict(Window=spec,**select(inference(folder,spec))[['estimate','ci_low','ci_high','p_value']].to_dict()) for spec in ['expanding','rolling']]))}

All model/level coverage and loss values are supplied in the separate [expanding summary](../results/extensions/tail_risk_2026/expanding/summary.csv), [rolling summary](../results/extensions/tail_risk_2026/rolling/summary.csv), [expanding inference](../results/extensions/tail_risk_2026/expanding/inference.csv), [rolling inference](../results/extensions/tail_risk_2026/rolling/inference.csv), and [acquisition record](../results/extensions/tail_risk_2026/acquisition.json).
'''
    else:text+=f'Acquisition/check status: {acquisition["status"]}. Exact recorded error: {acquisition.get("error","")}. No numerical 2026 conclusions are supplied. See the [acquisition record](../results/extensions/tail_risk_2026/acquisition.json).\n'
    text+=f'''
## Verification, implementation and reproduction

The original 41-test baseline passed before extension work, and an isolated real-cache full original pipeline replay plus audit passed. The final combined suite passed **{summary['tests_passed']} tests**. The core extension saved **{summary['core_risk_forecast_rows']:,} risk forecast rows** across two windows (each date/ETF/model/tail-level is one row) and **{summary['core_successful_refits']} successful refits**. Duplicated risk levels do not double the independent sample size. All core refits converged with zero recorded fit warnings/failures; no variance floors or undefined FZ0 observations occurred. Fitted t degrees of freedom range from {min(f['nu_min'] for f in fits.values()):.4f} to {max(f['nu_max'] for f in fits.values()):.4f}. {protected} protected original files still match their hashes.

Independent read-back checks use the saved CSVs: target returns and preceding information dates, all paired procedures, return-sign pinball losses, arch distribution quantiles and lower partial moments, empirical tail integration, return-sign FZ0, estimation lengths, held degrees of freedom, daily variance recursion, and rebuilt summary/backtest fields. Because arch's partial-moment gamma ratio can overflow at very high nu, the audit uses independent SciPy tail quadrature for nu>150. The forecast formula itself does not switch distributions. Each fit also matches the package's one-step variance. All 6,018 Gaussian forecast variances per window match their original saved counterparts within tolerance.

Coverage implementation also has hand-likelihood tests, including zero/all-hit cases; risk formulas have numerical-tail-integral tests; target/future perturbation tests include a refit date; pairing tests preserve exact synthetic cancellations. Synthetic returns occur only in tests/teaching examples. They are never empirical findings. Backtest summary read-back reuses the coverage implementation and is not a second independent derivation of every test; the separate hand calculations test the LR formulas.

Use the actual commands in [EXTENSION_GUIDE.md](../docs/EXTENSION_GUIDE.md). `scripts/run_tail_risk_extension.py` launches a new isolated run; `scripts/run_2026_risk_check.py` acquires and checks a separate vintage; `scripts/build_extension_report.py` renders this report from audited local evidence. Detailed predictions and diagnostics remain private under `.study-runs/`; aggregate summaries and evidence in `results/extensions/` are suitable for the public project. A public clone downloads a new vintage and cannot promise exact original-byte reproduction. No fresh-machine installation or GitHub publication is claimed.

## Limits, attribution and practical conclusion

The primary comparison does not establish a Student-t improvement. Some secondary means may look better, especially for rare-tail joint scores, but they are exploratory and their intervals and testing multiplicity must remain visible. Coverage, independence and scoring answer different questions. More parameters and an economically plausible heavy tail do not guarantee predictive improvement, and a non-significant diagnostic does not establish calibration. Two ETFs do not identify causal market-development effects. Daily adjusted ETF returns are not intraday realized volatility; squared returns are noisy variance proxies. Results concern one-day distribution forecasts, not transaction-cost-adjusted investment performance. Short 2026 history, revised prices, asymptotic rare-event tests and bootstrap assumptions all limit inference.

The completed contribution is an auditable comparison of innovation families and downside-risk evaluation, with the original inconclusive and partial-replication findings retained. A defensible next step would specify a future evaluation period before seeing it and collect more independent tail events. It would not search additional variants until a preferred p-value appears. Portfolio or college-application descriptions should explain the negative result, actual personal work and coding assistance honestly; this folder alone does not establish independent authorship or admissions suitability.

Method sources: [Bollerslev (1986), GARCH](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf); [arch standardized Student-t documentation](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.StudentsT.html); [Christoffersen (1998), interval forecast evaluation](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf); [Patton, Ziegel and Chen, joint VaR/ES scoring](https://arxiv.org/abs/1707.05108). We implement established scoring and coverage methods, not their full proposed semiparametric model study. Additional primary-source details appear in [extension methods](../docs/EXTENSION_GUIDE.md). Production fits use arch. Coding-agent assistance contributed implementation, tests, execution and writing; personal contributions require the owner's dated record.

## Historical study retained below

The following is the version-2 report, preserving its original question, inference seed, conclusions and numerical audit. Its term “primary” refers to the original cross-market QLIKE contrast. The extension's distinct designated primary comparison is defined above. Original verification dates and test counts describe that historical snapshot.

'''
    historical=(ROOT/'report/research_report_v2.md').read_text(encoding='utf-8')
    text+='\n'.join(historical.splitlines()[1:])+'\n'
    (ROOT/'report/research_report_v3.md').write_text(text,encoding='utf-8')
    document=render_html(text).replace('<title>Volatility replication and forecasting research</title>','<title>Student-t and tail-risk research report — version 3</title>')
    document=document.replace('</style>','@media(prefers-color-scheme:dark){body{background:#111b25;color:#dce6ee}h1,h2,h3,a{color:#80c8e1}th{background:#213749}tr:nth-child(even),code{background:#192b39}td,th{border-color:#3c4c59}figcaption{color:#b9c8d5}} table{display:block;overflow-x:auto}</style>')
    (ROOT/'report/research_report_v3.html').write_text(document,encoding='utf-8')
    write_json(PUBLIC/'reader_summary.json',summary)
    findings=f'''# Tail-risk extension: executed findings

22 November 2026. {summary['tests_passed']} tests passed; original-cache replay and extension audits passed; {protected} original files retain their hashes.

Primary expanding GJR-t minus GJR-N 95% VaR quantile loss, equal weight SPY/EEM: **{description(primary)}**. The analysis {decision}. Rolling sensitivity: {description(rolling)}. Negative would favor t. These are retrospective comparisons, not independent confirmation.

Core evidence: {summary['core_risk_forecast_rows']:,} risk rows, {summary['core_successful_refits']} converged refits, no fit warnings/failures or undefined scores. Separate 2026 check: {acquisition['status']}, latest actual session {acquisition.get('latest_actual_session','unavailable')}, {acquisition.get('paired_2026_sessions',0)} paired dates. Read the [consolidated report](../../../report/research_report_v3.html), [guide](../../../docs/EXTENSION_GUIDE.md), and per-window CSVs. FZ0 compares joint forecasts; no formal ES coverage test is claimed. Original findings are unchanged.
'''
    (PUBLIC/'FINDINGS.md').write_text(findings,encoding='utf-8')
    brief=f'''# Student-t and tail-risk extension: numerical brief

Executed 22 November 2026. The complete report is [research_report_v3.html](research_report_v3.html), with a [Markdown copy](research_report_v3.md). This brief supplies the separately named extension handoff report; original reports remain unchanged.

Primary expanding GJR-t minus GJR-N 95% VaR quantile loss, equal-weight SPY/EEM on 1,003 paired 2022–2025 targets: **{description(primary)}**. The analysis {decision}. Rolling sensitivity: {description(rolling)}. Negative favors t; a zero-containing interval does not establish equivalence. Original numerical replication remains partial and the original cross-market contrast remains inconclusive.

{table(pd.DataFrame(sensitivities))}

The separate 2026 real-provider check {acquisition['status']}, covering {acquisition.get('paired_2026_sessions',0)} matched sessions through {acquisition.get('latest_actual_session','unavailable')}. It is retrospective and all its comparisons are exploratory. Full model/market scores, exception counts, likelihood diagnostics, joint FZ0, descriptive tail severity and separately dated 2026 results are in the consolidated report and [results/extensions/](../results/extensions/). FZ0 and descriptive tail severity are not formal ES coverage tests.

Verification: {summary['tests_passed']} tests passed, original full replay and both core audits passed, {summary['core_risk_forecast_rows']:,} core risk rows, {summary['core_successful_refits']} successful refits, and {protected} protected original files unchanged. See [verification](../results/extensions/tail_risk/verification.json), [reproduction guide](../docs/EXTENSION_GUIDE.md) and [implementation hand-back](../docs/IMPLEMENTATION_HAND_BACK.md). Coding-agent assistance contributed implementation and writing; actual personal contributions must be recorded separately.
'''
    (ROOT/'report/research_extension_tail_risk.md').write_text(brief,encoding='utf-8')
    verification={'status':'passed','original_files_verified':protected,'original_replay_audit':baseline,
                  'tests':dict(suite.attrib),'core_audits':audits,'fit_summaries':fits,
                  'source_sha256':extension_hash(),'report_builder_sha256':sha256(Path(__file__)),
                  'report_sha256':sha256(ROOT/'report/research_report_v3.html'),'2026_status':acquisition['status']}
    write_json(PUBLIC/'verification.json',verification)
    print(f'Built report/research_report_v3.html and 3 extension figures. {description(primary)}')


if __name__=='__main__':main()
