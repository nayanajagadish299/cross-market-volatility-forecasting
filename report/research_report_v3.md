# From Volatility Asymmetry to Forecast Accuracy: Student-t and Tail Risk

Version 3, 22 November 2026. Consolidated reader report: the new risk extension is followed by the preserved historical study. The [version-2 historical report](research_report_v2.html) and original frozen artifacts remain unchanged. No new volatility model, untouched holdout, or formal ES coverage backtest is claimed.

## Extension abstract and conclusion

We extend the SPY/EEM walk-forward study with unit-variance Student-t GARCH/GJR innovations, 95% and 99% one-day Value-at-Risk (VaR) and Expected Shortfall (ES), empirical historical simulation, coverage diagnostics, and joint VaR/ES scoring. The single designated primary comparison is Student-t minus Normal GJR 95% VaR quantile loss, averaged equally across SPY and EEM with expanding estimation history. On 1,003 matched 2022–2025 sessions, the effect is **+0.000173761; 95% basic CI [-0.000404554, 0.000754752]; p = 0.5670**. The primary analysis **does not establish a difference in average loss between Student-t and Normal GJR**. The rolling estimate is -0.000622924; 95% basic CI [-0.001491167, 0.000448835]; p = 0.2168. A small positive primary estimate means slightly higher observed loss for t, not evidence that Normal is universally better. An interval containing zero does not establish equivalence.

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

| Window | Block | Estimate | 95% low | 95% high | p | Role |
| --- | --- | --- | --- | --- | --- | --- |
| expanding | 20 | 0.000173761 | -0.000404554 | 0.000754752 | 0.567 | primary |
| expanding | 10 | 0.000173761 | -0.000426865 | 0.000771911 | 0.5656 | exploratory/sensitivity |
| expanding | 40 | 0.000173761 | -0.000412163 | 0.000762139 | 0.5654 | exploratory/sensitivity |
| rolling | 20 | -0.000622924 | -0.00149117 | 0.000448835 | 0.2168 | exploratory/sensitivity |
| rolling | 10 | -0.000622924 | -0.00154856 | 0.000555522 | 0.2474 | exploratory/sensitivity |
| rolling | 40 | -0.000622924 | -0.00149203 | 0.000593321 | 0.26 | exploratory/sensitivity |

All fixed primary-effect intervals include zero. The sign changes under rolling estimation, which further limits a broad superiority claim. Negative differences favor t; differences are score units, not returns or money earned.

![Daily loss and 95%/99% VaR forecasts; GJR-t exceptions are marked and only prior information enters each threshold](../results/extensions/tail_risk/figures/risk_paths.png)

![Observed exception rates against their nominal targets; a large diagnostic p-value does not certify calibration](../results/extensions/tail_risk/figures/coverage.png)

## Full score and coverage summaries

### Expanding score table

| ETF | model | VaR level | mean_quantile_loss | mean_fz0 | mean_VaR | mean_ES | mean_qlike | variance_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EEM | EWMA-N | 99% | 0.0360082 | 1.32029 | 2.57804 | 2.95357 | 1.21448 | 3.22173 |
| EEM | EWMA-N | 95% | 0.124652 | 0.903309 | 1.82282 | 2.28589 | 1.21448 | 3.22173 |
| EEM | GARCH-N | 99% | 0.0354912 | 1.25736 | 2.70546 | 3.09955 | 1.18581 | 3.20619 |
| EEM | GARCH-N | 95% | 0.124478 | 0.888165 | 1.91291 | 2.39886 | 1.18581 | 3.20619 |
| EEM | GARCH-t | 99% | 0.0355463 | 1.24801 | 2.87855 | 3.50794 | 1.18658 | 3.20375 |
| EEM | GARCH-t | 95% | 0.124267 | 0.885831 | 1.88462 | 2.50761 | 1.18658 | 3.20375 |
| EEM | GJR-N | 99% | 0.0342654 | 1.21336 | 2.64195 | 3.02679 | 1.16057 | 3.11598 |
| EEM | GJR-N | 95% | 0.122549 | 0.874138 | 1.868 | 2.34255 | 1.16057 | 3.11598 |
| EEM | GJR-t | 99% | 0.0342096 | 1.20267 | 2.79357 | 3.38758 | 1.16022 | 3.11083 |
| EEM | GJR-t | 95% | 0.122272 | 0.871668 | 1.83955 | 2.43639 | 1.16022 | 3.11083 |
| EEM | HS250 | 99% | 0.0387944 | 1.38268 | 2.86422 | 3.33184 | — | — |
| EEM | HS250 | 95% | 0.126154 | 0.923934 | 1.82979 | 2.42983 | — | — |
| SPY | EWMA-N | 99% | 0.0382813 | 1.43661 | 2.42956 | 2.78346 | 1.02399 | 3.97701 |
| SPY | EWMA-N | 95% | 0.125808 | 0.894599 | 1.71783 | 2.15423 | 1.02399 | 3.97701 |
| SPY | GARCH-N | 99% | 0.036455 | 1.37129 | 2.39547 | 2.74441 | 1.00488 | 3.95446 |
| SPY | GARCH-N | 95% | 0.122998 | 0.861693 | 1.69373 | 2.124 | 1.00488 | 3.95446 |
| SPY | GARCH-t | 99% | 0.036236 | 1.29619 | 2.7221 | 3.51516 | 1.00359 | 3.976 |
| SPY | GARCH-t | 95% | 0.123534 | 0.860465 | 1.67193 | 2.34575 | 1.00359 | 3.976 |
| SPY | GJR-N | 99% | 0.0363204 | 1.38103 | 2.37181 | 2.7173 | 0.95904 | 3.81573 |
| SPY | GJR-N | 95% | 0.121009 | 0.848015 | 1.677 | 2.10302 | 0.95904 | 3.81573 |
| SPY | GJR-t | 99% | 0.0363341 | 1.29311 | 2.65927 | 3.39896 | 0.959702 | 3.81973 |
| SPY | GJR-t | 95% | 0.121635 | 0.851604 | 1.65121 | 2.29524 | 0.959702 | 3.81973 |
| SPY | HS250 | 99% | 0.047041 | 1.61572 | 3.00307 | 3.43681 | — | — |
| SPY | HS250 | 95% | 0.138246 | 1.01599 | 1.79577 | 2.44634 | — | — |

### Expanding coverage diagnostics

| ETF | model | VaR level | n | actual | expected | exception_rate | kupiec_p | exact_binomial_p_iid | independence_p | conditional_coverage_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EEM | EWMA-N | 99% | 1003 | 14 | 10.03 | 0.0139581 | 0.234519 | 0.201655 | 0.52876 | 0.404539 |
| EEM | EWMA-N | 95% | 1003 | 56 | 50.15 | 0.0558325 | 0.405042 | 0.384438 | 0.47185 | 0.545816 |
| EEM | GARCH-N | 99% | 1003 | 10 | 10.03 | 0.00997009 | 0.9924 | 1 | 0.653419 | 0.904065 |
| EEM | GARCH-N | 95% | 1003 | 48 | 50.15 | 0.0478564 | 0.753798 | 0.827887 | 0.832355 | 0.930914 |
| EEM | GARCH-t | 99% | 1003 | 10 | 10.03 | 0.00997009 | 0.9924 | 1 | 0.653419 | 0.904065 |
| EEM | GARCH-t | 95% | 1003 | 50 | 50.15 | 0.0498504 | 0.982654 | 1 | 0.733426 | 0.943432 |
| EEM | GJR-N | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.589634 | 0.719408 |
| EEM | GJR-N | 95% | 1003 | 49 | 50.15 | 0.0488534 | 0.867198 | 0.94223 | 0.287855 | 0.560574 |
| EEM | GJR-t | 99% | 1003 | 8 | 10.03 | 0.00797607 | 0.504278 | 0.634392 | 0.719707 | 0.75025 |
| EEM | GJR-t | 95% | 1003 | 51 | 50.15 | 0.0508475 | 0.90225 | 0.884703 | 0.238282 | 0.495144 |
| EEM | HS250 | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.129805 | 0.264138 |
| EEM | HS250 | 95% | 1003 | 52 | 50.15 | 0.0518445 | 0.789864 | 0.771805 | 0.0186336 | 0.0606099 |
| SPY | EWMA-N | 99% | 1003 | 18 | 10.03 | 0.0179462 | 0.0228928 | 0.016826 | 0.327773 | 0.0465536 |
| SPY | EWMA-N | 95% | 1003 | 61 | 50.15 | 0.0608175 | 0.127854 | 0.127417 | 0.875602 | 0.30992 |
| SPY | GARCH-N | 99% | 1003 | 18 | 10.03 | 0.0179462 | 0.0228928 | 0.016826 | 0.327773 | 0.0465536 |
| SPY | GARCH-N | 95% | 1003 | 66 | 50.15 | 0.0658026 | 0.0281786 | 0.0246226 | 0.466823 | 0.0690242 |
| SPY | GARCH-t | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.129805 | 0.264138 |
| SPY | GARCH-t | 95% | 1003 | 68 | 50.15 | 0.0677966 | 0.0139297 | 0.0134814 | 0.754098 | 0.0463019 |
| SPY | GJR-N | 99% | 1003 | 21 | 10.03 | 0.0209372 | 0.00239752 | 0.00201707 | 0.343009 | 0.00635715 |
| SPY | GJR-N | 95% | 1003 | 68 | 50.15 | 0.0677966 | 0.0139297 | 0.0134814 | 0.754098 | 0.0463019 |
| SPY | GJR-t | 99% | 1003 | 16 | 10.03 | 0.0159521 | 0.0812246 | 0.0770434 | 0.471144 | 0.168679 |
| SPY | GJR-t | 95% | 1003 | 68 | 50.15 | 0.0677966 | 0.0139297 | 0.0134814 | 0.146745 | 0.0169685 |
| SPY | HS250 | 99% | 1003 | 20 | 10.03 | 0.0199402 | 0.00532238 | 0.00386413 | 0.0607897 | 0.00354894 |
| SPY | HS250 | 95% | 1003 | 52 | 50.15 | 0.0518445 | 0.789864 | 0.771805 | 0.0186336 | 0.0606099 |

### Expanding paired equal-weight comparisons

| comparison | metric | alpha | estimate | ci_low | ci_high | p_value | role |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GJR-t minus GJR-N | quantile_loss | 0.05 | 0.000173761 | -0.000404554 | 0.000754752 | 0.567 | primary |
| GJR-t minus GJR-N | quantile_loss | 0.01 | -2.1042e-05 | -0.000848029 | 0.000936525 | 0.9294 | exploratory/sensitivity |
| GJR-t minus GJR-N | fz0 | 0.05 | 0.000559145 | -0.00791299 | 0.0100005 | 0.933 | exploratory/sensitivity |
| GJR-t minus GJR-N | fz0 | 0.01 | -0.0493097 | -0.110711 | 0.0224612 | 0.1648 | exploratory/sensitivity |
| GJR-t minus GJR-N | qlike | 0.05 | 0.000157814 | -0.00569731 | 0.00608221 | 0.9728 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | quantile_loss | 0.05 | 0.000162233 | -0.000287148 | 0.00056932 | 0.4576 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | quantile_loss | 0.01 | -8.19332e-05 | -0.00124132 | 0.00133284 | 0.8536 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | fz0 | 0.05 | -0.00178112 | -0.00796284 | 0.00547325 | 0.5706 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | fz0 | 0.01 | -0.0422222 | -0.112848 | 0.0409511 | 0.2908 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | qlike | 0.05 | -0.000259365 | -0.00488143 | 0.00429395 | 0.9246 | exploratory/sensitivity |

Full LR statistics, transitions, status flags and model/market/block sensitivities: [summary CSV](../results/extensions/tail_risk/expanding/summary.csv), [inference CSV](../results/extensions/tail_risk/expanding/inference.csv). QLIKE and variance RMSE repeat across tail levels because the variance forecast is the same. HS has no variance/QLIKE forecast in this design; blank entries are not zeros.

### Rolling score table

| ETF | model | VaR level | mean_quantile_loss | mean_fz0 | mean_VaR | mean_ES | mean_qlike | variance_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EEM | EWMA-N | 99% | 0.0360082 | 1.32029 | 2.57804 | 2.95357 | 1.21448 | 3.22173 |
| EEM | EWMA-N | 95% | 0.124652 | 0.903309 | 1.82282 | 2.28589 | 1.21448 | 3.22173 |
| EEM | GARCH-N | 99% | 0.0355406 | 1.26291 | 2.70048 | 3.09384 | 1.19583 | 3.22178 |
| EEM | GARCH-N | 95% | 0.12509 | 0.895291 | 1.90938 | 2.39444 | 1.19583 | 3.22178 |
| EEM | GARCH-t | 99% | 0.0356185 | 1.25402 | 2.87866 | 3.51257 | 1.19681 | 3.22124 |
| EEM | GARCH-t | 95% | 0.124817 | 0.892664 | 1.88213 | 2.50709 | 1.19681 | 3.22124 |
| EEM | GJR-N | 99% | 0.0346704 | 1.23153 | 2.6494 | 3.03532 | 1.17292 | 3.14896 |
| EEM | GJR-N | 95% | 0.123347 | 0.882222 | 1.87327 | 2.34915 | 1.17292 | 3.14896 |
| EEM | GJR-t | 99% | 0.0347312 | 1.22257 | 2.80634 | 3.39913 | 1.17273 | 3.14804 |
| EEM | GJR-t | 95% | 0.123009 | 0.878538 | 1.85065 | 2.44829 | 1.17273 | 3.14804 |
| EEM | HS250 | 99% | 0.0387944 | 1.38268 | 2.86422 | 3.33184 | — | — |
| EEM | HS250 | 95% | 0.126154 | 0.923934 | 1.82979 | 2.42983 | — | — |
| SPY | EWMA-N | 99% | 0.0382813 | 1.43661 | 2.42956 | 2.78346 | 1.02399 | 3.97701 |
| SPY | EWMA-N | 95% | 0.125808 | 0.894599 | 1.71783 | 2.15423 | 1.02399 | 3.97701 |
| SPY | GARCH-N | 99% | 0.0368429 | 1.34534 | 2.48216 | 2.84372 | 1.01125 | 3.97433 |
| SPY | GARCH-N | 95% | 0.12283 | 0.854554 | 1.75502 | 2.20086 | 1.01125 | 3.97433 |
| SPY | GARCH-t | 99% | 0.0368256 | 1.29685 | 2.72441 | 3.42667 | 1.00491 | 3.9734 |
| SPY | GARCH-t | 95% | 0.123199 | 0.853667 | 1.72314 | 2.35893 | 1.00491 | 3.9734 |
| SPY | GJR-N | 99% | 0.037002 | 1.34817 | 2.48072 | 2.84207 | 0.978897 | 3.95757 |
| SPY | GJR-N | 95% | 0.122014 | 0.844014 | 1.754 | 2.19959 | 0.978897 | 3.95757 |
| SPY | GJR-t | 99% | 0.0358386 | 1.26774 | 2.708 | 3.40014 | 0.9576 | 3.89357 |
| SPY | GJR-t | 95% | 0.121106 | 0.832877 | 1.71527 | 2.34507 | 0.9576 | 3.89357 |
| SPY | HS250 | 99% | 0.047041 | 1.61572 | 3.00307 | 3.43681 | — | — |
| SPY | HS250 | 95% | 0.138246 | 1.01599 | 1.79577 | 2.44634 | — | — |

### Rolling coverage diagnostics

| ETF | model | VaR level | n | actual | expected | exception_rate | kupiec_p | exact_binomial_p_iid | independence_p | conditional_coverage_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EEM | EWMA-N | 99% | 1003 | 14 | 10.03 | 0.0139581 | 0.234519 | 0.201655 | 0.52876 | 0.404539 |
| EEM | EWMA-N | 95% | 1003 | 56 | 50.15 | 0.0558325 | 0.405042 | 0.384438 | 0.47185 | 0.545816 |
| EEM | GARCH-N | 99% | 1003 | 10 | 10.03 | 0.00997009 | 0.9924 | 1 | 0.653419 | 0.904065 |
| EEM | GARCH-N | 95% | 1003 | 50 | 50.15 | 0.0498504 | 0.982654 | 1 | 0.733426 | 0.943432 |
| EEM | GARCH-t | 99% | 1003 | 9 | 10.03 | 0.00897308 | 0.739394 | 0.874267 | 0.686278 | 0.872056 |
| EEM | GARCH-t | 95% | 1003 | 50 | 50.15 | 0.0498504 | 0.982654 | 1 | 0.733426 | 0.943432 |
| EEM | GJR-N | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.589634 | 0.719408 |
| EEM | GJR-N | 95% | 1003 | 49 | 50.15 | 0.0488534 | 0.867198 | 0.94223 | 0.782312 | 0.949183 |
| EEM | GJR-t | 99% | 1003 | 7 | 10.03 | 0.00697906 | 0.309256 | 0.426521 | 0.753645 | 0.567695 |
| EEM | GJR-t | 95% | 1003 | 51 | 50.15 | 0.0508475 | 0.90225 | 0.884703 | 0.68585 | 0.914526 |
| EEM | HS250 | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.129805 | 0.264138 |
| EEM | HS250 | 95% | 1003 | 52 | 50.15 | 0.0518445 | 0.789864 | 0.771805 | 0.0186336 | 0.0606099 |
| SPY | EWMA-N | 99% | 1003 | 18 | 10.03 | 0.0179462 | 0.0228928 | 0.016826 | 0.327773 | 0.0465536 |
| SPY | EWMA-N | 95% | 1003 | 61 | 50.15 | 0.0608175 | 0.127854 | 0.127417 | 0.875602 | 0.30992 |
| SPY | GARCH-N | 99% | 1003 | 16 | 10.03 | 0.0159521 | 0.0812246 | 0.0770434 | 0.251988 | 0.113468 |
| SPY | GARCH-N | 95% | 1003 | 57 | 50.15 | 0.0568295 | 0.330971 | 0.310342 | 0.885164 | 0.616944 |
| SPY | GARCH-t | 99% | 1003 | 12 | 10.03 | 0.0119641 | 0.544241 | 0.522254 | 0.129805 | 0.264138 |
| SPY | GARCH-t | 95% | 1003 | 61 | 50.15 | 0.0608175 | 0.127854 | 0.127417 | 0.684474 | 0.288878 |
| SPY | GJR-N | 99% | 1003 | 16 | 10.03 | 0.0159521 | 0.0812246 | 0.0770434 | 0.251988 | 0.113468 |
| SPY | GJR-N | 95% | 1003 | 56 | 50.15 | 0.0558325 | 0.405042 | 0.384438 | 0.47185 | 0.545816 |
| SPY | GJR-t | 99% | 1003 | 13 | 10.03 | 0.0129611 | 0.367388 | 0.337351 | 0.55881 | 0.561511 |
| SPY | GJR-t | 95% | 1003 | 63 | 50.15 | 0.0628116 | 0.0728895 | 0.0695822 | 0.250249 | 0.103383 |
| SPY | HS250 | 99% | 1003 | 20 | 10.03 | 0.0199402 | 0.00532238 | 0.00386413 | 0.0607897 | 0.00354894 |
| SPY | HS250 | 95% | 1003 | 52 | 50.15 | 0.0518445 | 0.789864 | 0.771805 | 0.0186336 | 0.0606099 |

### Rolling paired equal-weight comparisons

| comparison | metric | alpha | estimate | ci_low | ci_high | p_value | role |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GJR-t minus GJR-N | quantile_loss | 0.05 | -0.000622924 | -0.00149117 | 0.000448835 | 0.2168 | exploratory/sensitivity |
| GJR-t minus GJR-N | quantile_loss | 0.01 | -0.000551345 | -0.00187847 | 0.00148218 | 0.4982 | exploratory/sensitivity |
| GJR-t minus GJR-N | fz0 | 0.05 | -0.00741084 | -0.0167392 | 0.00421205 | 0.1782 | exploratory/sensitivity |
| GJR-t minus GJR-N | fz0 | 0.01 | -0.0446961 | -0.106971 | 0.0320986 | 0.2306 | exploratory/sensitivity |
| GJR-t minus GJR-N | qlike | 0.05 | -0.0107442 | -0.0172168 | -0.00204307 | 0.0214 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | quantile_loss | 0.05 | 4.85869e-05 | -0.000465022 | 0.0005064 | 0.8212 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | quantile_loss | 0.01 | 3.03419e-05 | -0.000891755 | 0.00112067 | 0.9954 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | fz0 | 0.05 | -0.00175714 | -0.00683498 | 0.00372775 | 0.5022 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | fz0 | 0.01 | -0.0286963 | -0.0849124 | 0.0374421 | 0.365 | exploratory/sensitivity |
| GARCH-t minus GARCH-N | qlike | 0.05 | -0.00268199 | -0.0051806 | -6.12177e-05 | 0.046 | exploratory/sensitivity |

Full LR statistics, transitions, status flags and model/market/block sensitivities: [summary CSV](../results/extensions/tail_risk/rolling/summary.csv), [inference CSV](../results/extensions/tail_risk/rolling/inference.csv). QLIKE and variance RMSE repeat across tail levels because the variance forecast is the same. HS has no variance/QLIKE forecast in this design; blank entries are not zeros.

### Descriptive tail severity on exception dates

| window | ETF | model | alpha | exceptions | mean_exception_loss | mean_ES_on_exception_dates | mean_excess_over_VaR | maximum_excess_over_VaR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanding | EEM | GJR-N | 0.01 | 12 | 3.29848 | 3.04777 | 0.638212 | 2.7186 |
| expanding | EEM | GJR-N | 0.05 | 49 | 2.31082 | 2.1766 | 0.575147 | 3.59864 |
| expanding | EEM | GJR-t | 0.01 | 8 | 3.42149 | 3.22647 | 0.760237 | 2.52292 |
| expanding | EEM | GJR-t | 0.05 | 51 | 2.29291 | 2.27463 | 0.575108 | 3.61565 |
| expanding | SPY | GJR-N | 0.01 | 21 | 2.50578 | 2.20396 | 0.58204 | 2.44186 |
| expanding | SPY | GJR-N | 0.05 | 68 | 2.11391 | 2.00206 | 0.517422 | 3.20698 |
| expanding | SPY | GJR-t | 0.01 | 16 | 2.45366 | 2.38502 | 0.584585 | 2.02653 |
| expanding | SPY | GJR-t | 0.05 | 68 | 2.06838 | 2.11795 | 0.545666 | 3.1644 |

These means condition on each model’s own realized VaR exceptions, so the selected dates differ by model. They are descriptive magnitudes, not unbiased ES-calibration statistics or a formal ES backtest. The [full descriptive table](../results/extensions/tail_risk/tail_diagnostics.csv) includes every core model and window; zero-exception groups would have undefined conditional means rather than fabricated zeros.

![Paired score effects and fixed uncertainty intervals; the orange point is the sole designated primary comparison](../results/extensions/tail_risk/figures/score_differences.png)

## Separate 2026 check and provider-vintage caveat

Public acquisition succeeded for 224 paired sessions from 2026-01-02 through **2026-11-20**, as of 2026-11-22. Both estimation windows and their independent saved-artifact audits passed. This is an additional historical period on a newly retrieved provider vintage, not an untouched prospective test. All 2026 comparisons are labeled exploratory; the 21-target refit schedule restarts in 2026.

The analogous expanding 95% VaR effect is +0.000418449; 95% basic CI [-0.000872531, 0.001703825]; p = 0.5058. The rolling counterpart is +0.000789346; 95% basic CI [-0.000633106, 0.002098958]; p = 0.2564. With only 2.24 expected 99% hits per model/market, tail-test power is especially limited.

The refreshed extract changes 7,219 prior SPY/EEM return cells by more than 1e-8 percentage points, with maximum absolute difference 0.000145204 percentage points across 4,023 matched original sessions. These small provider-vintage changes are recorded, and the original cache and historical results are preserved. Do not append 2026 rows to the original frozen study or claim identical input bytes.

| Window | estimate | ci_low | ci_high | p_value |
| --- | --- | --- | --- | --- |
| expanding | 0.000418449 | -0.000872531 | 0.00170383 | 0.5058 |
| rolling | 0.000789346 | -0.000633106 | 0.00209896 | 0.2564 |

All model/level coverage and loss values are supplied in the separate [expanding summary](../results/extensions/tail_risk_2026/expanding/summary.csv), [rolling summary](../results/extensions/tail_risk_2026/rolling/summary.csv), [expanding inference](../results/extensions/tail_risk_2026/expanding/inference.csv), [rolling inference](../results/extensions/tail_risk_2026/rolling/inference.csv), and [acquisition record](../results/extensions/tail_risk_2026/acquisition.json).

## Verification, implementation and reproduction

The original 41-test baseline passed before extension work, and an isolated real-cache full original pipeline replay plus audit passed. The final combined suite passed **60 tests**. The core extension saved **48,144 risk forecast rows** across two windows (each date/ETF/model/tail-level is one row) and **768 successful refits**. Duplicated risk levels do not double the independent sample size. All core refits converged with zero recorded fit warnings/failures; no variance floors or undefined FZ0 observations occurred. Fitted t degrees of freedom range from 4.9546 to 12.2608. 90 protected original files still match their hashes.

Independent read-back checks use the saved CSVs: target returns and preceding information dates, all paired procedures, return-sign pinball losses, arch distribution quantiles and lower partial moments, empirical tail integration, return-sign FZ0, estimation lengths, held degrees of freedom, daily variance recursion, and rebuilt summary/backtest fields. Because arch's partial-moment gamma ratio can overflow at very high nu, the audit uses independent SciPy tail quadrature for nu>150. The forecast formula itself does not switch distributions. Each fit also matches the package's one-step variance. All 6,018 Gaussian forecast variances per window match their original saved counterparts within tolerance.

Coverage implementation also has hand-likelihood tests, including zero/all-hit cases; risk formulas have numerical-tail-integral tests; target/future perturbation tests include a refit date; pairing tests preserve exact synthetic cancellations. Synthetic returns occur only in tests/teaching examples. They are never empirical findings. Backtest summary read-back reuses the coverage implementation and is not a second independent derivation of every test; the separate hand calculations test the LR formulas.

Use the actual commands in [EXTENSION_GUIDE.md](../docs/EXTENSION_GUIDE.md). `scripts/run_tail_risk_extension.py` launches a new isolated run; `scripts/run_2026_risk_check.py` acquires and checks a separate vintage; `scripts/build_extension_report.py` renders this report from audited local evidence. Detailed predictions and diagnostics remain private under `.study-runs/`; aggregate summaries and evidence in `results/extensions/` are suitable for the public project. A public clone downloads a new vintage and cannot promise exact original-byte reproduction. No fresh-machine installation or GitHub publication is claimed.

## Limits, attribution and practical conclusion

The primary comparison does not establish a Student-t improvement. Some secondary means may look better, especially for rare-tail joint scores, but they are exploratory and their intervals and testing multiplicity must remain visible. Coverage, independence and scoring answer different questions. More parameters and an economically plausible heavy tail do not guarantee predictive improvement, and a non-significant diagnostic does not establish calibration. Two ETFs do not identify causal market-development effects. Daily adjusted ETF returns are not intraday realized volatility; squared returns are noisy variance proxies. Results concern one-day distribution forecasts, not transaction-cost-adjusted investment performance. Short 2026 history, revised prices, asymptotic rare-event tests and bootstrap assumptions all limit inference.

The completed contribution is an auditable comparison of innovation families and downside-risk evaluation, with the original inconclusive and partial-replication findings retained. A defensible next step would specify a future evaluation period before seeing it and collect more independent tail events. It would not search additional variants until a preferred p-value appears. Portfolio or college-application descriptions should explain the negative result, actual personal work and coding assistance honestly; this folder alone does not establish independent authorship or admissions suitability.

Method sources: [Bollerslev (1986), GARCH](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf); [arch standardized Student-t documentation](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.StudentsT.html); [Christoffersen (1998), interval forecast evaluation](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf); [Patton, Ziegel and Chen, joint VaR/ES scoring](https://arxiv.org/abs/1707.05108). We implement established scoring and coverage methods, not their full proposed semiparametric model study. Additional primary-source details appear in [extension methods](../docs/EXTENSION_GUIDE.md). Production fits use arch. Coding-agent assistance contributed implementation, tests, execution and writing; personal contributions require the owner's dated record.

## Historical study retained below

The following is the version-2 report, preserving its original question, inference seed, conclusions and numerical audit. Its term “primary” refers to the original cross-market QLIKE contrast. The extension's distinct designated primary comparison is defined above. Original verification dates and test counts describe that historical snapshot.


Updated reader copy with an expanded results conclusion. The [original report](research_report.md) and its empirical estimates are preserved.

## An Engle–Patton replication audit and a cross-ETF walk-forward extension

## 1. Abstract

This study audits a targeted replication of Engle and Patton (2001) and evaluates whether adding a negative-shock variance term improves forecasts differently for SPY and EEM. The original author dataset is used for the replication. Percentage log returns, Gaussian likelihood, constant-mean GARCH and variance-form GJR are compared with published reference values, with an explicit initialization and covariance audit. The forecasting extension uses separately fitted zero-mean GARCH/GJR procedures and EWMA, daily state updates, chronological validation and final retrospective evaluation. The primary cross-market QLIKE contrast is 0.020593, with a 95% paired-block basic confidence interval [-0.011532, 0.052791], p=0.2052, over 1,003 synchronized dates. The primary interval includes zero; this experiment does not establish a cross-market difference and does not demonstrate equivalence. The bounded original-paper audit is complete, but exact numerical reproduction of all selected published estimates and significance claims is not established.

## 2. Motivation and contribution

Volatility models estimate the dispersion of future returns rather than their direction. Persistent variance and different responses to positive and negative shocks are familiar empirical features, but fitting such features historically does not guarantee more accurate forecasts. The project therefore separates an original-data replication from a new forecast comparison. GARCH, GJR, EWMA, Gaussian quasi-likelihood, QLIKE and the block bootstrap are established methods, not inventions of this project.

The computational contribution is a traceable comparison of published and modern-package calculations, an independently checked likelihood/filter/covariance implementation, and a reproducible empirical extension. The original historical/EWMA/GARCH experiments and their expanded-history follow-up are retained privately in the verified archive. This redesigned comparison was chosen after those results were known. It is retrospective and exploratory, not a newly untouched confirmatory test. No claim of first-in-literature novelty or a causal effect of market development is made.

## 3. Literature and replication scope

The review screens six surveys and thirteen original papers, with actual inspection depth and data availability documented in the literature matrix. Older surveys emphasize the importance of targets and forecast evaluation; recent work expands the model universe but often requires richer or licensed intraday data. Public code is not sufficient when the original inputs are unavailable. Engle–Patton was selected because its empirical equations, reference outputs and author-supplied daily data are accessible. Hansen–Lunde and Patton motivate careful forecast comparison and treatment of noisy proxies. The detailed review distinguishes selected-section reading, abstract screening and full-paper reading.

The replication targets Tables 1, 2 and 4: moments and two constant-mean Gaussian variance models. Every transcribed number is marked as a reference target. Other paper tables, the exogenous-variance model and the full suite of original long-horizon plots are outside scope. Full-sample filtered volatility is descriptive and is not labelled an out-of-sample forecast. The source paper's model names are mapped by their equations: the variance-threshold model uses power two and is called GJR here, avoiding confusion with a power-one scale model.

## 4. Data and preprocessing

The author file contains 3,131 prices from August 1988 to August 2000 and 3,130 calculated returns. Its 109 zero returns are retained. The source's repeating prices are not newly forward-filled observations. For the ETF extension, explicit Yahoo Adj Close observations cover 2010-01-04 through 2025-12-31, giving 4,024 matched prices and 4,023 returns. Both ETFs must share exactly the same observed sessions; no prices are filled or silently removed to create alignment. Simultaneous provider omissions cannot be detected without an independent exchange calendar.

Returns are r_t=100 log(P_t/P_(t−1)). Variances and variance RMSE use squared percentage points (%²); annualization by sqrt(252) is confined to descriptive volatility figures. Yahoo adjustments account for provider-defined distributions and splits, yielding total-return-like historical prices rather than executable investor returns. Historical revisions, taxes, fees and exact reinvestment are outside scope. Raw bytes, extraction metadata, options and SHA-256 hashes are retained privately. Public download access does not grant redistribution rights.

SPY proxies US large-cap equity exposure and EEM diversified emerging-market exposure. Both trade as USD-listed US-session ETFs; EEM embeds currencies, sectors and nonsynchronous underlying closes. They cannot identify a general developed/emerging-market law. The design compares separately estimated procedures across exposures; it does not transfer parameters learned on one ETF to the other.

## 5. Mathematical methods

For the historical replication r_t=mu+epsilon_t and epsilon_t=sqrt(h_t) z_t, with standard Gaussian z_t. GARCH uses h_t=omega+alpha epsilon_(t−1)²+beta h_(t−1). The variance-form asymmetric model adds gamma I(epsilon_(t−1)<0) epsilon_(t−1)². The mean, intercept and dynamic coefficients are estimated jointly. Parameters satisfy positivity constraints; under symmetric standardized innovations, expected variance persistence is alpha+beta+gamma/2. Strictly less than one is required for the usual finite long-run variance. A large beta by itself is not the complete persistence measure.

Equal-magnitude negative and positive residuals differ in their next-variance contribution by gamma times the squared magnitude. This is a conditional response association, not identification of a causal balance-sheet leverage mechanism. The news-impact chart fixes a shared prior variance. For symmetric GARCH, long-run variance is omega/(1−alpha−beta) when defined, and variance-shock half-life is log(.5)/log(alpha+beta), in observation steps. Boundary behavior and near-integration restrict interpretation.

The ETF extension deliberately imposes zero mean for both GARCH variants. This differs from the paper replication and maintains a common daily variance target under the negligible conditional-mean approximation. With a nonzero conditional mean, squared returns estimate the conditional second moment, not variance alone. EWMA uses decay 0.94, initialized from the first 60 training returns' sample variance, then updated causally without resetting at evaluation boundaries.

Gaussian estimation can be interpreted as quasi-maximum likelihood under regularity assumptions, but numerical convergence does not prove correct specification. Symmetric innovations, tails, stationary moments and structural stability remain assumptions. Robust covariance and residual diagnostics are reported; they do not automatically fix model misspecification.

## 6. Original-data numerical audit

The audit executes 16 fixed combinations: package versus sample-variance backcast, two optimizer tolerances, and automatic versus published-reference starting values, separately for GARCH/GJR. The main replication specification is fixed to the package backcast and tight tolerance. Its higher-likelihood deterministic start is selected within that same likelihood specification, never by closeness to the printed coefficients. All attempts and warnings are retained. Reference starting values are starting points, not substituted estimates. Audit failures: 0.

The independent filter reproduces the package conditional variances and Gaussian objective. An analytic per-observation score and an independently differenced Hessian reconstruct the sandwich covariance. The comparison below quantifies agreement with the package; this checks the modern calculation rather than assuming the historical implementation used identical conventions.

| model | max_relative_SE_difference | Hessian_condition |
| --- | --- | --- |
| GARCH | 0.000603967 | 699.746 |
| GJR_variance_form | 0.000353911 | 849.695 |

A BIC grid over p=1,…,5 and q=1,2 uses a common author return sample. Successful grid fits: 10/10; failed fits: 0. The computed best BIC order is (1,1); the reference order is not forced to win. Full results and optimizer warnings are in the replication directory.

| table | section | key | published_value | reproduced | matches_printed_precision |
| --- | --- | --- | --- | --- | --- |
| 1 | moments | mean | 0.055 | 0.0550373 | True |
| 1 | moments | variance_ddof1 | 0.8254 | 0.825335 | False |
| 1 | moments | skewness_biased | -0.5266 | -0.526624 | True |
| 1 | moments | pearson_kurtosis_biased | 9.0474 | 9.04738 | True |
| 2 | GARCH.parameters | mu | 0.0603 | 0.059537 | False |
| 2 | GARCH.parameters | omega | 0.0082 | 0.00721237 | False |
| 2 | GARCH.parameters | alpha[1] | 0.0399 | 0.0372458 | False |
| 2 | GARCH.parameters | beta[1] | 0.9505 | 0.954416 | False |
| 2 | GARCH.robust_standard_errors | mu | 0.0143 | 0.0148423 | False |
| 2 | GARCH.robust_standard_errors | omega | 0.0025 | 0.00469399 | False |
| 2 | GARCH.robust_standard_errors | alpha[1] | 0.0104 | 0.0148419 | False |
| 2 | GARCH.robust_standard_errors | beta[1] | 0.0105 | 0.0192054 | False |
| 4 | GJR_variance_form.parameters | mu | 0.0509 | 0.0509097 | True |
| 4 | GJR_variance_form.parameters | omega | 0.0184 | 0.016827 | False |
| 4 | GJR_variance_form.parameters | alpha[1] | 0.0151 | 0.0148106 | False |
| 4 | GJR_variance_form.parameters | gamma[1] | 0.0654 | 0.0612757 | False |
| 4 | GJR_variance_form.parameters | beta[1] | 0.9282 | 0.932582 | False |
| 4 | GJR_variance_form.robust_standard_errors | mu | 0.0151 | 0.0138433 | False |
| 4 | GJR_variance_form.robust_standard_errors | omega | 0.0024 | 0.0174421 | False |
| 4 | GJR_variance_form.robust_standard_errors | alpha[1] | 0.007 | 0.00754759 | False |
| 4 | GJR_variance_form.robust_standard_errors | gamma[1] | 0.0083 | 0.0501659 | False |
| 4 | GJR_variance_form.robust_standard_errors | beta[1] | 0.0073 | 0.045708 | False |

There are 4 matches at printed precision among 22 reference quantities. Mean, skewness and Pearson kurtosis reproduce their printed values; variance and several fitted quantities differ. In the modern GJR fit, the negative-to-positive point response ratio is 5.137, while the robust normal-approximation gamma p-value is 0.2219. This point asymmetry must not be confused with reproducing the paper's reported uncertainty. The exact parameter/significance replication remains partial. Backcast changes and starting values do not resolve all differences; original presample/software details were not recovered. No data were trimmed or altered to chase the table. The discrepancy is an observed result and a limit on replication, not an invented correction or an allegation about the authors.

![Original-data fitted news-impact curves](../results/figures/04_news_impact.png)

## 7. Forecasting design and information timing

Training runs through 2018-12-31; validation covers 2019-01-01 through 2021-12-31; retrospective final scoring covers 2022-01-01 through 2025-12-31. No hyperparameter grid is selected using final losses. A freeze artifact records settings, source and data hashes after validation and before scoring the new GJR comparison. It is a local integrity aid, not externally verifiable preregistration, and cannot erase prior exposure to historical outcomes.

At target t, only returns through t−1 are used. Both estimated models refit every 21 target sessions on expanding observations. Between fits, parameters stay fixed while conditional variance updates daily with the latest observed return and its sign. At a refit, the independent one-step recursion is checked against the package forecast. Target dates, information-end dates, fit dates, parameters, diagnostics and convergence are saved. Target and future perturbation tests include refit boundaries.

## 8. Out-of-sample forecast accuracy

QLIKE(h,y)=log(h)+y/h is calculated on every date, with y=r² and strictly positive h. Lower loss is better; outcome-only constants are omitted, allowing zero realized returns. Under a shared change of return units the log-scale constant cancels from paired model differences. RMSE=sqrt(mean((h−y)²)) is in %² and gives extreme noisy proxies large weight. Absolute QLIKE levels across ETF return distributions do not directly measure universal forecasting difficulty.

| ETF | model | n | mean_qlike | rmse_pct2 |
| --- | --- | --- | --- | --- |
| EEM | EWMA | 1003 | 1.21448 | 3.22173 |
| EEM | GARCH | 1003 | 1.18581 | 3.20619 |
| EEM | GJR | 1003 | 1.16057 | 3.11598 |
| SPY | EWMA | 1003 | 1.02399 | 3.97701 |
| SPY | GARCH | 1003 | 1.00488 | 3.95446 |
| SPY | GJR | 1003 | 0.95904 | 3.81573 |

![Retrospective final forecast performance](../results/figures/08_model_performance.png)

## 9. Primary hypothesis and uncertainty

For ETF m, d_(m,t)=QLIKE_(GJR,m,t)−QLIKE_(GARCH,m,t). The primary estimand is Delta=E[d_(EEM,t)−d_(SPY,t)]. The two-sided null is Delta=0. Negative d favors GJR within an ETF; negative Delta means its relative loss differential is more favorable for EEM. Neither sign requires GJR to win on both exposures.

The estimated contrast is **0.020593**, 95% basic CI **[-0.011532, 0.052791]**, centered equal-tail bootstrap p=**0.2052**, n=1003. The primary interval includes zero; this experiment does not establish a cross-market difference and does not demonstrate equivalence.

Paired circular moving blocks use the same sampled dates for SPY/EEM, preserve within-block order, concatenate ceil(n/l) blocks and truncate to n. Main length is 20; supporting lengths are also fixed before new scoring. There are 9,999 draws with seed 20271101. If q_a is a bootstrap-mean quantile, the basic interval is [2 Delta_hat−q_(1−a/2), 2 Delta_hat−q_(a/2)]. Null evidence uses centered replicate means, a doubled smaller tail and a plus-one finite-simulation adjustment. Approximate p-values and interval decisions can differ slightly near thresholds through Monte Carlo resolution and interpolation; the stated primary decision is interval zero exclusion.

| specification | block_length | estimate | ci_low | ci_high | p_value | n |
| --- | --- | --- | --- | --- | --- | --- |
| expanding | 20 | 0.0205929 | -0.0115318 | 0.0527914 | 0.2052 | 1003 |
| expanding | 10 | 0.0205929 | -0.0106933 | 0.0500988 | 0.188 | 1003 |
| expanding | 40 | 0.0205929 | -0.0135178 | 0.0551449 | 0.2306 | 1003 |
| rolling | 20 | 0.0094377 | -0.0187827 | 0.0384943 | 0.5072 | 1003 |
| rolling | 10 | 0.0094377 | -0.0171766 | 0.0352216 | 0.4764 | 1003 |
| rolling | 40 | 0.0094377 | -0.0210176 | 0.0412521 | 0.55 | 1003 |

Within-ETF p-values are supporting evidence, with Holm adjustments for the two-market supporting family recorded separately. The single primary cross-market hypothesis is not selected from those results. Alternative blocks are not independent discoveries or a menu from which to pick significance. Basic confidence intervals describe repeated-sample uncertainty under maintained assumptions; inclusion of zero is not proof of equality or adequate power for equivalence. This bootstrap concerns the realized forecast-loss process conditional on the chosen procedures and does not refit models inside every resample.

## 10. One estimation-window robustness check

The robustness specification changes only GARCH/GJR parameter memory to the most recent 1,260 prior matched sessions. Models, target dates, zero-mean convention, likelihood, refit schedule, loss, seed and block lengths remain fixed. EWMA follows the same unchanged path. The rolling contrast is 0.009438, interval [-0.018783, 0.038494], p=0.5072. Its interval zero-exclusion conclusion agrees with the primary specification. This is a sensitivity check on the same outcomes, not independent replication or an optimized window search.

![Paired effects under both fixed specifications](../results/figures/09_paired_inference.png)

## 11. Limitations and interpretation

The historical numerical replication is partial despite a complete bounded audit. The source file's original presample and software conventions are not fully specified, and robust standard-error differences materially affect the asymmetry inference. The independent covariance check supports the modern computation but does not explain every historical discrepancy. Only selected source tables are targeted.

The extension uses two ETF proxies and one historical evaluation period already examined in a predecessor project. It cannot support a causal claim about market development or unqualified universal generalization. USD exposure, sectors, fund construction and nonsynchronous underlying trading are confounded. Adjusted data can be revised, simultaneous missing sessions can escape matching checks, and daily squared returns are noisy proxies under an approximate zero mean.

Gaussian symmetric standardized innovations and a fixed 21-target schedule are restrictive. Expanding windows may adapt slowly; fixed windows can increase parameter uncertainty. Near-unit persistence and structural changes can challenge bootstrap stability and effective sample size. Circular blocks introduce artificial joins and do not preserve every long-range dependency. The bootstrap does not encompass all specification search, data revisions or numerical-convention uncertainty. A significant fitted coefficient does not guarantee a useful forecast, and a favorable average loss does not establish trading value.

## 12. Conclusion: project results

### The answer to the research question

The project asked whether adding a negative-shock response to GARCH improves volatility forecasts differently for SPY and EEM. The answer is that this retrospective experiment **did not establish a cross-market difference in that improvement**. This is the primary conclusion. It is not proof that the two improvements are equal.

GJR produced the lowest average QLIKE among EWMA, GARCH and GJR for both ETFs under both estimation windows. There is therefore a favorable descriptive ranking for GJR in this sample. The ranking and the uncertainty calculation answer different questions: the best observed average does not by itself establish a general advantage across future samples.

### The main evidence in one table

The table uses the preselected block length of 20. A within-ETF effect is GJR QLIKE minus GARCH QLIKE, so a negative estimate favors GJR. The cross-market contrast is EEM's difference minus SPY's difference. Confidence intervals are pointwise 95% basic paired-block intervals. Supporting within-ETF p-values use the two-market Holm adjustment; the primary contrast is a separate hypothesis.

| Comparison | Loss difference | 95% basic interval | p-value | Conclusion |
| --- | --- | --- | --- | --- |
| SPY: GJR minus GARCH | -0.045835 | [-0.078137, -0.012159] | 0.0196 (Holm) | Supporting evidence favors GJR |
| EEM: GJR minus GARCH | -0.025242 | [-0.050136, 0.000637] | 0.0554 (Holm) | Main interval includes zero |
| Primary cross-market contrast | 0.020593 | [-0.011532, 0.052791] | 0.2052 | Difference not established |
| Rolling-window contrast | 0.009438 | [-0.018783, 0.038494] | 0.5072 | Difference not established |

### What happened within each ETF?

For SPY, the expanding-window loss difference was about **−0.045835**, with interval **[−0.078137, −0.012159]** and supporting Holm p = **0.0196**. These results provide retrospective supporting evidence that the GJR procedure improved average QLIKE relative to GARCH under the stated design and assumptions.

For EEM, the expanding-window difference was about **−0.025242**, with interval **[−0.050136, 0.000637]** and supporting Holm p = **0.0554**. The point estimate favors GJR, but the main interval includes zero. EEM's supporting decision changes under the length-10 sensitivity, so it should not be described as a robustly established gain.

These effects are differences in a forecast loss, not percentage trading profits or guaranteed reductions in risk. A significant result for SPY and a nonsignificant result for EEM do not themselves prove that the effects differ; that requires the cross-market comparison.

### Did the improvements differ across the ETFs?

The primary expanding-window contrast was **+0.020593**, with interval **[−0.011532, 0.052791]** and p = **0.2052**, using **1,003 matched target dates** in 2022–2025. The positive point estimate suggests a larger observed GJR advantage for SPY. However, the interval includes negative values, zero and positive values, so the experiment does not establish an unequal expected advantage.

The fixed 1,260-session rolling-window check gave contrast **+0.009438**, interval **[−0.018783, 0.038494]**, p = **0.5072**. Its interval also includes zero. All specified cross-market intervals at block lengths 10, 20 and 40 contain zero in both windows. Thus the primary non-exclusion of zero is not overturned by those checks. The checks share the same historical outcomes and are not independent replications.

It would be incorrect to say that p = 0.2052 is the probability that there is no difference. It is a tail-evidence calculation under the stated null-centered resampling reference. It would also be incorrect to conclude equivalence: no negligible-effect margin or equivalence test was specified.

### What did the original-paper replication establish?

The targeted Engle–Patton audit used the original author sample and completed sixteen convention fits, ten BIC candidates and independent likelihood/filter/covariance checks. GARCH(1,1) had the lowest BIC in the tested grid. Mean, skewness, Pearson kurtosis and the GJR mean matched their printed reference precision: **4 of 22 recorded quantities** matched in total.

Several printed coefficients and robust standard errors remained unmatched. In particular, modern robust uncertainty gave the original-data asymmetric coefficient a normal-reference p-value of about **0.2219**, so the source's apparent significance was not reproduced. The independent numerical implementation closely agreed with the modern package, but did not identify every cause of the historical discrepancy. This is a **completed bounded audit with partial exact numerical replication**, not a claim of full reproduction.

The 4/22 count is a rounding-agreement count, not a percentage grade for the project. It combines small numerical differences with more consequential uncertainty differences. The full comparison remains available so each discrepancy can be assessed separately.

### How strong is the overall conclusion?

The recorded empirical run produced **12,036 final forecasts** across the two windows, **384 successful estimated-model refits**, no recorded refit warnings or variance-floor activations, and nine figures. The recorded implementation verification had **37 passing tests**, and the saved-artifact audit passed. These checks support the correctness of specified calculations and information timing; they do not prove the model assumptions or add independent market observations.

The study compares only two ETF proxies, uses daily squared returns as noisy variance proxies under a zero-mean approximation, and evaluates restrictive Gaussian procedures on historical outcomes already inspected during predecessor work. Currency, sector, fund-composition and trading-hour differences are confounded. The freeze protects local integrity but does not create a genuinely untouched holdout. No causal claim about market development, universal model superiority or trading profitability is supported.

### A conclusion you can explain in plain language

> GJR looked better on average for both ETFs, and the SPY improvement had clearer supporting evidence. But once we directly compared the improvements and allowed for paired, dependent daily losses, we could not establish that they differed across the ETFs. The rolling check led to the same narrow conclusion. The original-paper audit also found important numerical differences, so exact replication remains partial.

The next defensible step would be a new, pre-specified prospective evaluation or further documented reconciliation of the original numerical conventions. Searching more variants of the same history merely to obtain a smaller p-value would not strengthen this conclusion.

## References and attribution

[Engle & Patton (2001), What good is a volatility model?](https://doi.org/10.1088/1469-7688/1/2/305). [Original author data](https://public.econ.duke.edu/~ap172/dowjones.txt).

[Bollerslev (1986), Generalized autoregressive conditional heteroskedasticity](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf).

[Hansen & Lunde (2005), A forecast comparison of volatility models](https://doi.org/10.1002/jae.800).

[Patton (2011), Volatility forecast comparison using imperfect volatility proxies](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf).

[Künsch (1989), The jackknife and the bootstrap for general stationary observations](https://doi.org/10.1214/aos/1176347265).

[Lamoureux & Lastrapes (1990), Persistence in variance, structural change, and the GARCH model](https://doi.org/10.1080/07350015.1990.10509794).

[arch model specification](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.GARCH.html). Broader survey coverage and access limits are in the literature matrix and review. Initial implementation, execution and documentation received coding-agent assistance. Applicant review, modification and independent understanding must be recorded honestly in the contribution document.
