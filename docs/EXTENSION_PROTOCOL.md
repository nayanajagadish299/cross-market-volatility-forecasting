# Tail-risk extension protocol

Written 22 November 2026 before executing the extension comparisons. This is a local design record for retrospective exploratory research, not an untouched prospective preregistration. Original 2022–2025 outcomes and the original Gaussian comparison were already inspected.

The original package, data, reports, freezes, figures and saved empirical results are preserved. New code lives in `src/tail_risk_extension/`; its independent specification is `extensions/tail_risk/config.json`. Detailed observations stay under ignored `.study-runs/`; only summary tables, figures and metadata enter `results/extensions/tail_risk/`.

## Primary question

Does replacing Gaussian innovations with standardized Student-t innovations in GJR improve one-day 95% VaR quantile loss, averaged equally across SPY and EEM, under expanding estimation history? The single two-sided primary estimand is mean[0.5(d_SPY+d_EEM)], where d is GJR-t minus GJR-N quantile loss. Negative favors the t procedure. The basic 95% paired circular block interval uses length 20, 9,999 draws and seed 20261122. Lengths 10/40 and rolling estimation are fixed sensitivities, not opportunities to select significance. No primary model is chosen by coverage-test p-values.

## Fixed procedures

Evaluation is 2022–2025 on the original matched SPY/EEM real-data cache; original training history begins in 2010. Compare zero-mean Gaussian GARCH/GJR, unit-variance Student-t GARCH/GJR, Normal-mapped EWMA (.94, first 60-return sample variance), and causal historical simulation using 250 prior returns. Model variances are percentage-points squared; returns and loss thresholds are percentage points. Estimated models refit every 21 target sessions and states update daily. Repeat with 1,260-prior-session rolling fits. Each training slice excludes its target. Student-t degrees of freedom are estimated only at each prior-data refit and held fixed until the next refit.

Each statistical model uses the same arch optimizer settings: power 2, zero mean, maximum 2,000 iterations, tolerance 1e-9; only the innovation family or asymmetric term differs. Record every warning and convergence result. Invalid fits stop and retain evidence rather than substitute a baseline. All compared targets must match exactly.

## Risk definitions and evaluation

For left-tail probability a=.05 or .01, loss L=-r, VaR=-sigma*z_a and ES is minus the conditional lower-tail return mean. Exceedance uses strict L>VaR. Normal ES=sigma*phi(z_a)/a. Student-t uses s=sqrt((nu-2)/nu), x=t_nu.ppf(a), z=s*x and ES=sigma*s*(nu+x²)/(nu-1)*t_nu.pdf(x)/a, requiring nu>2. Empirical HS quantiles use the inverse empirical CDF; ES integrates that step quantile over [0,a], including a fractional boundary weight. No clamping of negative empirical loss thresholds is allowed.

Quantile loss in loss units is (1-a-I[L<VaR])*(L-VaR); ties have zero contribution. Joint VaR/ES FZ0 loss is max(L-VaR,0)/(a*ES)+VaR/ES+log(ES)-1 on the positive-ES domain. We validate it independently against the return-sign form and expected-score integration. It is a proper joint score, not a formal ES coverage test. Undefined FZ0 values are counted, not silently dropped. No Acerbi–Szekely backtest is claimed.

Report per-market/model/level exception counts, expected counts, rate, Kupiec coverage LR and chi-square reference p, Christoffersen independence/conditional-coverage LR with transition counts, plus exact binomial coverage p under IID Bernoulli hits. Handle 0/all hits with limiting log likelihoods. Independence and conditional coverage are undefined when transition rows cannot both be identified; report null values and reason. All these diagnostic p-values are exploratory/unadjusted and cannot certify a model. Roughly 10 expected 99% exceptions in 1,003 dates limits power.

Secondary results include QLIKE, variance RMSE, joint FZ0 score, each market separately, 99% quantile loss, symmetric models, and rolling windows. Only the primary comparison receives a decision statement; no unreported multiple-comparison search is performed.

## Optional 2026 data gate

Attempt a separate public-provider vintage through the as-of date 22 November 2026. Record the latest actually retrieved session and provider metadata. Use all available prior history for causal fits and a separately reset 21-target refit schedule starting in 2026. Validate matched calendars, positivity and return calculations without filling/intersecting. If acquisition fails, preserve the exact failure and omit numerical 2026 claims. Do not relabel existing 2026 history as prospective; 99% tail tests on the shorter sample are especially weak. No optional regime, spillover or intraday expansion is included.

## Evidence and limits

Before scoring, save an extension-code/config/input freeze and a protected-baseline manifest. Record tests, original baseline replay, per-fit diagnostics, failures, private forecasts and audit. Independently recalculate saved risk thresholds, hits, losses, transition tests and summaries. Gaussian forecasts must match the historical baseline on the original vintage. Do not overwrite any original report or original test XML. A new extension report, conclusion and tutorial lessons will distinguish established results from new evidence.

Method sources: [arch standardized Student-t](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.StudentsT.html), [Christoffersen (1998)](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf), [Patton, Ziegel and Chen](https://arxiv.org/abs/1707.05108). These are established methods, not new theory. Coding assistance and actual personal contributions must be disclosed.
