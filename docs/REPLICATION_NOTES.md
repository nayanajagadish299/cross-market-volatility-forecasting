# Replication scope and numerical reconciliation

The completed audit targets Tables 1, 2 and 4 in Engle and Patton (2001), *What good is a volatility model?*, Quantitative Finance 1(2), 237–245. The [author PDF](https://public.econ.duke.edu/~ap172/vol_paper_final.pdf) and [original dataset](https://public.econ.duke.edu/~ap172/dowjones.txt) were retrieved during the review. Reference transcriptions are in `data/reference/published_targets.csv`, separately from computed outputs.

The raw file has 3,131 prices and 3,130 percentage log returns. Repeating prices and 109 zero returns are retained. The source's calendar is part of the original-file replication; no additional prices were filled. Pearson kurtosis is distinct from excess kurtosis. Both population and sample variance are retained because the printed variance is not exactly recovered.

`results/replication/convention_audit.csv` contains sixteen genuine fits: two initializations, two tolerances and two deterministic starting conventions, separately for the symmetric and asymmetric models. All attempts are retained. Reference parameters are only a labelled starting point, never substituted estimates. The main convention uses the package backcast and tight tolerance, selecting the better likelihood of its two starts within that same specification. It is not selected by proximity to the printed table.

The independent implementation in `models.py` constructs conditional variance and the per-observation Gaussian negative log likelihood, derives the analytic score recursively, holds the recorded backcast fixed, finite-differences the summed score for a Hessian, and constructs sandwich covariance H^-1 (sum score_t score_t') H^-1. The filter, likelihood and robust uncertainty are compared with `arch`. Agreement and Hessian conditioning are in `summary.json`. This checks the modern computation rather than assuming identical historical software conventions.

The audit recovers the printed mean, skewness and Pearson kurtosis, and its ten-model BIC comparison selects GARCH(1,1). Several parameters and robust standard errors remain different. In particular, modern robust uncertainty for the asymmetric coefficient does not reproduce the source's significance claim. The complete comparison is `published_comparison.csv`; do not describe it as an exact reproduction.

Backcasts, starts and tolerances do not recover all quantities. Original presample observations and exact historical likelihood/covariance details were not established. They are possible unresolved sources of difference, not demonstrated causes. The bounded audit is complete with **partial exact numerical replication** as its observed outcome. No observations were altered or deleted to force agreement. This is not an allegation about the authors.

The paper's variance-threshold equation uses `p=1, o=1, q=1, power=2.0`, corresponding to GJR in `arch`. Power one would be a different scale model. Original fits use a constant mean; the ETF comparison uses zero mean for both estimated models to share the same negligible-mean interpretation of squared returns.

Other source tables, exogenous variance regressors and the complete set of long-horizon figures are outside scope. The explanatory news-impact and persistence figures are not claimed to reproduce every source chart. Full-sample filtered variance is not an out-of-sample forecast.
