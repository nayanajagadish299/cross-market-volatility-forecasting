# Research methods and technical discussion

Current project note, 22 November 2026: this historical guide is supplemented by the Student-t and VaR/ES extension. Read [the current report](../report/research_report_v3.html) and [extension guide](EXTENSION_GUIDE.md). Its primary equal-weight GJR-t minus GJR-N 95% quantile-loss effect is +0.000173761, 95% interval [-0.000404554, 0.000754752], p=.5670: improvement is not established. Be able to explain unit-variance t scaling, prior-only nu estimation, VaR versus ES, quantile loss versus coverage, why FZ0 is not a formal ES backtest, and why the separate 224-date 2026 check is historical/exploratory. Keep the original inconclusive contrast and partial-replication finding in the story. See [research contributions](CONTRIBUTIONS.md) for attribution and the documented individual validation work.

## The central story

The project first audits selected original-data results in Engle–Patton (2001). It then asks whether adding a negative-shock term to symmetric GARCH improves forecasts differently for SPY and EEM. A fixed rolling-window check assesses sensitivity to parameter memory. These are established methods applied in a transparent empirical design; no new volatility theory is claimed.

The numerical audit is complete but exact reproduction is partial. Mean, skewness, Pearson kurtosis and the BIC-selected order agree with the selected source results. Several coefficients and robust standard errors do not. An independently implemented filter, score and covariance agree with the modern package. This supports the modern calculation without proving what caused the historical difference. Never say the source's asymmetry significance was reproduced when it was not.

## What is volatility?

Conditional variance describes uncertainty about a future return given present information; volatility is its square root. A daily variance of 4 %² means daily volatility of 2%. Annualizing with sqrt(252) is a convention, not a forecast that variance stays constant for a year. Volatility predicts dispersion rather than the direction of returns.

Latent variance is not observed directly. A single squared return is a noisy proxy, and its conditional expectation equals variance plus the squared conditional mean. The ETF extension assumes a negligible daily conditional mean for both estimated models. The historical replication keeps the source's constant mean, so its innovation is r−mu.

## GARCH, GJR and EWMA

GARCH uses omega+alpha times the previous squared innovation+beta times previous variance. GJR additionally uses gamma times the previous squared innovation when that innovation is negative. In the paper's variance form, `arch` uses power two. Its power-one TARCH scale model is a different equation even though terminology overlaps.

With omega=.1, alpha=.1, beta=.8, gamma=.2 and previous variance=1, a residual +2 yields variance .1+.1×4+.8=1.3. A residual −2 yields .1+.3×4+.8=2.1. The difference is gamma×4=.8. With gamma=0 the fixed-parameter equation reduces to symmetric GARCH. This is a useful hand calculation and an actual automated test.

EWMA recursively combines .94 of prior variance and .06 of the previous squared return. Its initial forecast is the first 60 training returns' sample variance. It has fixed decay and no separately fitted long-run intercept. It is a context benchmark; the primary comparison is GJR versus GARCH.

GARCH persistence is alpha+beta, not beta alone. Under symmetric unit-variance standardized innovations GJR persistence is alpha+beta+gamma/2. Strictly below one supports a finite conventional long-run variance. A positive gamma is a conditional sign association; it does not identify a causal corporate-leverage mechanism. A fitted asymmetry coefficient can fail to improve forecasts because estimation error or misspecification outweighs its flexibility.

## What does maximum likelihood do?

Gaussian negative log likelihood is proportional to log(h)+epsilon²/h. The optimizer estimates the mean and variance parameters for the source replication, or only variance parameters under the ETF zero-mean specification. Numerical convergence says the optimizer reported success. It does not prove Gaussian innovations, stable parameters or correct standard errors.

Robust sandwich covariance combines curvature (the Hessian) and the variation in per-observation scores. The independent implementation differentiates the variance recursion analytically for scores and differences the score sum for curvature. Compare the package and independent standard errors in `results/replication/summary.json`. The calculation holds the recorded initial backcast fixed. Read the convention ledger before attributing a discrepancy to a specific cause.

## Why chronological evaluation?

At target t, the most recent allowable return is t−1. Parameters are refitted every 21 target dates, but variance is updated daily in between. Holding variance constant between fits would implement a different procedure. Observed evaluation returns may update a later forecast; they may not enter earlier forecasts.

The leakage test changes target and later returns, including a scheduled refit date, and requires forecasts through that target to remain unchanged. Same-target losses may change because the realized outcome changed. Same-target predictions must not. Every saved row includes an information date.

A full-sample filtered volatility plot uses parameters estimated from the whole sample, so it is descriptive rather than genuine out-of-sample evidence. The historical extension also uses already examined outcomes from predecessor work. A local freeze records integrity before the redesigned comparison; it cannot retroactively create a pristine holdout or external preregistration.

## Losses and the cross-market hypothesis

QLIKE is log(h)+y/h, with h>0 and y>=0. Lower average loss is better. With h=2 and y=4, it is log(2)+2, approximately 2.6931. The omitted outcome-only constants cancel from model comparisons, and the chosen loss remains defined for a zero return. It need not be nonnegative. RMSE squares variance errors and is sensitive to extreme realized proxies.

For each ETF/date, d=QLIKE_GJR−QLIKE_GARCH. Negative d favors GJR. The primary contrast is mean(d_EEM−d_SPY). A negative contrast means the GJR relative differential is more favorable for EEM; it does not establish that GJR wins on both ETFs. A positive contrast is not evidence that EEM is inherently harder to forecast.

An independent two-sample test would discard shared dates and serial dependence. The paired circular moving-block bootstrap resamples the same contiguous date blocks for both markets, wrapping at the boundary and truncating concatenated blocks to the original length. Main length is 20, with 10/40 sensitivity, 9,999 draws and seed 20271101. This preserves local serial ordering and contemporaneous pairing but assumes sufficiently stable weak dependence. It does not reproduce every structural break or refit models inside every bootstrap sample.

## Confidence and robustness

The basic interval is [2theta_hat−q_.975, 2theta_hat−q_.025]. A 95% interval procedure targets repeated-sample coverage under assumptions; it does not assign a 95% probability to a fixed parameter after observing this interval. Inclusion of zero is not proof of equality or a powered equivalence test. Null evidence uses centered bootstrap means and a finite-simulation adjustment. Supporting two-market p-values receive a separate Holm correction; the main contrast is a single stated hypothesis.

The one robustness check replaces expanding parameter estimation with the last 1,260 matched sessions. It does not retune model orders, likelihood, dates or inference. Report both outcomes even if they disagree. Differences in statistical significance do not, by themselves, prove that the underlying effects differ.

## Questions to prepare for

Can you reconstruct one return and forecast update? Why preserve zeros in the source file? Why use power two? Why does the replication use constant mean while the ETF extension uses zero mean? What uncertainty did the historical table fail to reproduce? What does the independent covariance check establish, and what does it leave unresolved? Why are the two bootstrap market columns sampled together? Why does a fitted coefficient not establish forecasting value? How do currency exposure and trading hours limit the interpretation of EEM?

Recompute the point contrast from `paired_differences.csv` in a spreadsheet, verify a between-refit update against diagnostics, run the tests and audit, and write your own short interpretation of `results/FINDINGS.md`. Record those real contributions and disclose coding assistance. The project's value depends on being able to defend its calculations and limitations, not on claiming an impressive result without understanding it.
