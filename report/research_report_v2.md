# From Volatility Asymmetry to Forecast Accuracy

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
