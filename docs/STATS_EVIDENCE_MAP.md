# Statistical evidence map

| Concept | Equation / issue | Implementation | Executed evidence / interview check |
| --- | --- | --- | --- |
| Percentage log returns | 100 log(P_t/P_(t−1)) | `common.py`, `data.py` | Data validation and known-return test; explain units |
| Moment conventions | ddof 0/1; biased skew; Pearson kurtosis | `replication.py` | Moments and published comparison; explain why variance mismatch remains |
| Conditional versus unconditional variance | h_t versus long-run omega/(1−rho) | `models.py`, `replication.py` | Fitted paths and persistence fields; distinguish latent variance from squared return |
| Gaussian QML | log(h)+epsilon²/h | `models.py` | Package and independent objective agreement; explain convergence limits |
| Recursive analytic score | Derivative of h_t with fixed backcast | `models.py` | Finite-difference score tests |
| Robust covariance | H^-1 sum(s_t s_t') H^-1 | `models.py`, `replication.py` | Independent/package SE comparison and Hessian condition |
| Asymmetry | gamma I(epsilon<0) epsilon² | `models.py` | ±2 hand example; gamma=0 special case; power-two mapping |
| Persistence | alpha+beta; GJR symmetry-adjusted gamma/2 | `replication.py` | Summary/decay figure; assumptions and boundary interpretation |
| Information sets | h_t uses returns through t−1 | `forecasting.py` | Information dates and future-perturbation test at refit |
| Forecast losses | QLIKE and variance RMSE | `evaluation.py` | Daily losses; independent audit recomputation |
| Paired hypothesis | Delta=E[d_EEM−d_SPY], d=L_GJR−L_GARCH | `evaluation.py`, `inference.py` | Paired difference CSV, primary estimate and sign interpretation |
| Dependence | Circular contiguous blocks, shared market indexes | `inference.py` | Pair-preservation and persistent-AR interval tests |
| Null evidence | Centered replicate means; equal-tail p | `inference.py` | Zero-contrast test; explain why uncentered draws are not a null distribution |
| Basic confidence interval | Reflect bootstrap quantiles about point estimate | `inference.py` | Inference CSV; explain repeated-sample coverage |
| Supporting multiplicity | Two-market Holm family | `inference.py` | Separate supporting p-value column; distinguish primary contrast |
| Robustness | Expanding versus last 1,260 observations | `forecasting.py`, `pipeline.py` | Same dates and EWMA paths, independently audited training lengths |
| Reproducibility | Frozen configuration/source/data/reference hashes | `common.py`, `pipeline.py` | Freeze rejection test, manifests and audit |
| Replication limits | Numerical agreement is not implied by matching signs | `replication.py`, report | Sixteen-fit audit, BIC grid and unresolved source uncertainty |

Every source target is labelled separately from computed findings. Synthetic data occur only in tests; passing them does not supply an empirical conclusion. See the report for all observed effects and limits.
