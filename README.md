# Cross-Market Volatility Forecasting & Financial Tail Risk

**Financial econometrics · Quantitative risk · Reproducible empirical research**

An empirical study of asymmetric volatility and downside-risk forecasts for SPY (US equities) and EEM (emerging-market equities). The study combines a targeted replication audit of Engle–Patton (2001), chronological volatility forecasting, and a Student-t tail-risk extension.

[Full research report (Markdown)](report/research_report_v3.md) · [HTML report](report/research_report_v3.html) · [Reproducibility validation](docs/REPRODUCIBILITY_VALIDATION.md)

## Research questions and findings

| Research question | Main finding |
| --- | --- |
| Can selected Engle–Patton estimates be reproduced at printed precision? | Partial numerical replication: 4 of 22 reference quantities match; discrepancies in parameters and robust uncertainty remain documented. |
| Does the GJR negative-shock term improve variance forecasts differently across SPY and EEM? | Expanding-window cross-market QLIKE contrast: 0.020593; 95% CI [−0.011532, 0.052791]; p = 0.2052. A differential improvement is not established. |
| Do Student-t innovations improve 95% VaR forecasts relative to Gaussian GJR? | Equal-weight expanding-window quantile-loss difference: +0.000173761; 95% CI [−0.000404554, 0.000754752]; p = 0.5670. Improvement is not established. |

The rolling-window sensitivity results also have confidence intervals containing zero. These are exploratory retrospective comparisons: inconclusive results do not establish equivalence, causality, or universal model superiority. See [volatility findings](results/FINDINGS.md) and [tail-risk findings](results/extensions/tail_risk/FINDINGS.md).

## Research scope and validation

| Study | Forecast records | Successful refits |
| --- | ---: | ---: |
| Historical volatility forecasting | 12,036 | 384 |
| Historical tail-risk extension | 48,144 | 768 |
| Separate 2026 tail-risk analysis | 10,752 | 176 |
| **Total** | **70,932** | **1,328** |

**60 passing automated tests · 12 research figures · all internal execution and statistical audits passed in the validated runs.**

The 2026 analysis covers 224 matched trading sessions from 2 January to 20 November 2026. Risk records include different models, quantile levels and estimation windows; they are not independent observations. Real provider data were used, with no synthetic substitution in empirical results.

## Research design

| Component | Specification |
| --- | --- |
| Source-paper audit | Author DJIA/T-bill dataset, August 1988–August 2000; GARCH and variance-form GJR; likelihood, score and sandwich covariance checks; ten-model BIC grid |
| ETF data | Yahoo explicit adjusted close; percentage log returns; matching observed sessions without forward filling |
| Historical split | Training 2010–2018; validation 2019–2021; evaluation 2022–2025 |
| Volatility models | EWMA (decay 0.94), Gaussian GARCH and GJR-GARCH |
| Tail-risk models | Gaussian/standardized Student-t GARCH and GJR, EWMA-N, HS250 |
| Estimation | Expanding and rolling (1,260 prior sessions); refits every 21 targets; daily prior-information state updates |
| Evaluation | QLIKE, RMSE, 95%/99% VaR quantile loss, joint FZ0 VaR/ES score, coverage and independence diagnostics |
| Inference | Paired circular block bootstrap; 9,999 draws, primary block length 20; sensitivity lengths 10 and 40 |

For each market, the historical loss differential is GJR minus GARCH QLIKE; the primary contrast is the mean EEM differential minus the SPY differential. Negative within-market differences favor GJR. For the Student-t comparison, negative GJR-t minus GJR-N quantile loss favors Student-t. The original bootstrap seed is 20271101; the tail-risk seed is 20261122. Full specifications: [replication notes](docs/REPLICATION_NOTES.md), [statistical evidence map](docs/STATS_EVIDENCE_MAP.md), [extension protocol](docs/EXTENSION_PROTOCOL.md).

## Research figures

| Volatility forecast evaluation | Tail-risk evaluation |
| --- | --- |
| ![Paired inference for cross-market QLIKE](results/figures/09_paired_inference.png) | ![Paired tail-risk score differences](results/extensions/tail_risk/figures/score_differences.png) |

## Reproduce the analysis

Python 3.12, from the repository root in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/run_new_study.py
```

The baseline launcher creates an isolated study under `.study-runs/<UTC timestamp>/`, acquires real data and executes all seven research stages. To run the tail-risk extension against the new data vintage, replace `<UTC timestamp>` with the directory printed by that command:

```powershell
.\.venv\Scripts\python.exe scripts/run_tail_risk_extension.py --data-root ".study-runs/<UTC timestamp>" --new-vintage
.\.venv\Scripts\python.exe scripts/run_2026_risk_check.py --as-of 2026-11-22
```

The 2026 launcher refreshes its saved summaries locally; retain the published vintage separately. With the original private input bytes available, `scripts/run_new_study.py --use-cache` supports an isolated historical replay. See [reproduction guide](docs/REPRODUCING.md) and [extension guide](docs/EXTENSION_GUIDE.md) for all commands, including original-cache validation.

Fresh provider execution and installation were validated on 29 November 2026. All 90 protected files were verified with the original research cache; the fresh repository environment verified all 67 available protected files. Strict cross-environment QLIKE equality was not established; the largest observed expanding-window difference was 2.643e-9. Within-environment comparison matched all 12,036 Gaussian variance values exactly. These are computational reproducibility checks, not independent external replication.

## Repository structure

| Path | Purpose |
| --- | --- |
| `src/volatility_research/` | Data validation, replication, volatility forecasts, inference and reporting |
| `src/tail_risk_extension/` | Distributional risk forecasts, VaR/ES, scoring, backtests and audits |
| `tests/` | Automated numerical, leakage, integrity and integration tests |
| `results/` | Aggregate findings, statistical tables, audit evidence and figures |
| `report/` | Consolidated report and historical report versions |
| `docs/` | Research protocol, methods, literature, validation and attribution |

Raw provider observations, private caches and observation-level forecasts are excluded from Git. Fresh acquisition requires network access and may yield revised data. The dependency lock pins versions, not binary hashes. Exact replay requires the original input bytes and compatible numerical environment.

## Limitations and attribution

Daily squared returns are noisy variance proxies; provider session matching cannot detect common omissions; two ETFs cannot isolate a causal market-development effect. Sparse tail exceptions limit coverage-test power, and FZ0 is a joint scoring rule, not a formal ES coverage test. The 2026 analysis is retrospective and exploratory, not a prospective holdout. No trading-profit claim or new statistical theory is made.

Research foundations include [Engle–Patton (2001)](https://doi.org/10.1088/1469-7688/1/2/305), [Bollerslev (1986)](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf), [Hansen–Lunde (2005)](https://doi.org/10.1002/jae.800), [Patton (2011)](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf), [Christoffersen (1998)](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf), [Patton, Ziegel and Chen](https://arxiv.org/abs/1707.05108) and [Künsch (1989)](https://doi.org/10.1214/aos/1176347265). Production estimation uses `arch`. See the [literature review](docs/LITERATURE_REVIEW.md) and [contribution record](docs/CONTRIBUTIONS.md) for method sources and documented contributions.


<details>
<summary>Historical baseline verification (19 November 2026)</summary>

<!-- VERIFIED_STATUS_START -->
Verified locally on 19 November 2026: **37 tests passed**, the documented `all` command passed, and the independent artifact audit passed. The final evaluation contains **12,036 forecasts**, **384 successful refits**, no refit warnings, no floor activations and **9 figures**.

| Primary cross-market contrast | Estimate | 95% basic interval | Bootstrap p |
| --- | --- | --- | --- |
| Expanding | 0.020593 | [-0.011532, 0.052791] | 0.2052 |
| Rolling | 0.009438 | [-0.018783, 0.038494] | 0.5072 |

Both intervals include zero. Exact numerical replication of all selected paper estimates remains partial. See [verification](docs/VERIFICATION.md) and [execution log](docs/EXECUTION_LOG.md).
<!-- VERIFIED_STATUS_END -->

</details>
