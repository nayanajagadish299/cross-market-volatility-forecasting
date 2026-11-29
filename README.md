# From Volatility Asymmetry to Forecast Accuracy

**An Engle–Patton replication audit, cross-ETF volatility comparison, and Student-t downside-risk extension.**

This project audits selected original-paper results, then tests whether a negative-shock variance term improves GARCH forecasts differently for SPY and EEM. It includes a five-year rolling-window check, paired block-bootstrap uncertainty, leakage tests and an independently audited report.

**Start with the [consolidated version-3 report](report/research_report_v3.html)** or [Markdown copy](report/research_report_v3.md). It includes the new extension and the complete historical study. The [version-2 historical report](report/research_report_v2.html) and [original verified report](report/research_report.html) remain preserved. [Original findings](results/FINDINGS.md) and [extension findings](results/extensions/tail_risk/FINDINGS.md) distinguish the questions.

## Student-t and tail-risk extension — completed 22 November 2026

The new separate package adds standardized Student-t GARCH/GJR, one-day 95%/99% VaR and ES, HS250, coverage/independence diagnostics, quantile loss, joint FZ0 scoring and paired block uncertainty. The primary equal-weight SPY/EEM GJR-t minus GJR-N 95% VaR loss difference is **+0.000173761**, 95% CI **[-0.000404554, +0.000754752]**, p=**.5670**. It does **not establish a Student-t improvement**. Negative would favor t; an interval containing zero does not establish equivalence.

A separate real-provider 2026 check passed on **224 matched sessions through 20 November**, with its own provenance and exploratory results. The original cache and conclusions remain unchanged. The combined **60 tests**, original full replay and extension audits passed; all 90 protected original files retain their hashes. See the [extension guide and actual run commands](docs/EXTENSION_GUIDE.md), [fixed protocol](docs/EXTENSION_PROTOCOL.md), and [execution evidence](results/extensions/tail_risk/verification.json). FZ0 is a joint score, not a formal ES coverage test. The original study and both extensions are historically evaluated research, not a prospective holdout.

For implementation and methods, read the [reproduction guide](docs/REPRODUCING.md), [statistical evidence map](docs/STATS_EVIDENCE_MAP.md) and [replication notes](docs/REPLICATION_NOTES.md).

## What is replicated and what is new?

| Component | Scope |
| --- | --- |
| Targeted replication | Engle–Patton Tables 1, 2 and 4: moments, constant-mean Gaussian GARCH, variance-form GJR and robust uncertainty |
| Numerical audit | Sixteen fixed initialization/tolerance/start combinations; independent filter, analytic score and sandwich covariance; ten-model BIC grid |
| Forecasting extension | Separately fitted zero-mean GARCH/GJR and EWMA for SPY/EEM |
| Primary contrast | Paired cross-market difference in GJR-minus-GARCH daily QLIKE |
| One robustness check | Last 1,260 prior sessions instead of expanding parameter history |

The bounded original-paper audit is complete, but **exact numerical replication is partial**: some printed parameters and robust standard errors remain unmatched. Those differences remain in the report. No new volatility model, causal market-development effect or independent confirmation from already inspected historical data is claimed.

<!-- VERIFIED_STATUS_START -->
Verified locally on 19 November 2026: **37 tests passed**, the documented `all` command passed, and the independent artifact audit passed. The final evaluation contains **12,036 forecasts**, **384 successful refits**, no refit warnings, no floor activations and **9 figures**.

| Primary cross-market contrast | Estimate | 95% basic interval | Bootstrap p |
| --- | --- | --- | --- |
| Expanding | 0.020593 | [-0.011532, 0.052791] | 0.2052 |
| Rolling | 0.009438 | [-0.018783, 0.038494] | 0.5072 |

Both intervals include zero. Exact numerical replication of all selected paper estimates remains partial. See [verification](docs/VERIFICATION.md) and [execution log](docs/EXECUTION_LOG.md).
<!-- VERIFIED_STATUS_END -->

Release-workflow checks on 20 November 2026: **41 tests passed**, and the isolated full pipeline plus audit passed using the original real-data cache. Published performance and inference were reproduced within numerical tolerance. See [release verification](results/release_readiness.json). Fresh-environment installation and provider downloads were subsequently validated on 29 November 2026.

## Install and run

Use Python 3.12. From the repository root in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/run_new_study.py
```

The last command creates a separate study under `.study-runs/<UTC timestamp>/`, downloads missing public observations, runs all seven stages, and writes a new freeze for that input vintage. It preserves the published report, original freeze and saved results in this repository. Open the printed run directory's `report/research_report.html`; its audit is `results/audit.json`.

New provider downloads have new provenance timestamps and may contain revisions, so they are not promised to reproduce the published numbers exactly. Never score newly downloaded data against the published freeze. Exact replay needs the same private input bytes. If that original cache is available locally, use:

```powershell
.\.venv\Scripts\python.exe scripts/run_new_study.py --use-cache
```

You can choose a new, nonexistent destination with `--output .study-runs/my-run`. Existing destinations are refused. The dependency lock records versions, not binary hashes or guaranteed cross-platform arithmetic. Provider downloads require network access; there is no synthetic empirical fallback. A managed HTTPS proxy may require trusted roots exported by `scripts/Export-WindowsTrust.ps1`; TLS verification remains enabled.

For the prepared local workspace, the equivalent command is:

```powershell
& '..\.tools\python\python.exe' scripts/run_new_study.py --use-cache
```

That parent runtime is a local convenience and is not part of the GitHub repository. `scripts/run.ps1` and `python -m volatility_research.cli all --root PATH` operate on an already prepared study root. See the [reproduction guide](docs/REPRODUCING.md) for the individual stages. The frozen research source is unchanged; a separate launcher handles the new-run directory.

## What belongs in GitHub?

The public repository contains source, tests, configuration, dependency files, reference targets, reports, figures, summary results and research documentation. Personal tutorials and their authoring tools, cached observations, local study runs, private archives, runtimes and generated caches stay local through `.gitignore`. Observation-level forecast/loss CSVs are regenerated rather than uploaded. `.gitattributes` preserves the exact file bytes used by recorded fingerprints.

## Fixed experimental design

| Choice | Specification |
| --- | --- |
| Original inputs | Author DJIA/T-bill file, August 1988–August 2000; repeating prices retained |
| ETF inputs | Yahoo explicit Adj Close, January 2010–December 2025; matched sessions, no filling |
| Returns | `100*log(P_t/P_(t-1))`, percentage points |
| Training / validation / evaluation | 2010–2018 / 2019–2021 / 2022–2025 |
| ETF estimated models | Zero mean, Gaussian innovations; constant mean is retained for source-paper replication |
| Refit / state update | Every 21 targets / every observed session |
| EWMA | Decay .94; first 60 training returns initialize sample variance |
| Main inference | Paired circular blocks of 20, 9,999 draws, seed 20271101, 95% basic CI |
| Block sensitivity | Lengths 10 and 40, always reported |
| Supporting within-ETF tests | Two-market Holm adjustment, separately identified |

For market m, `d_m = QLIKE_GJR − QLIKE_GARCH`. The primary contrast is `mean(d_EEM − d_SPY)`. Negative within-ETF differences favor GJR; a negative contrast means its differential is more favorable for EEM. A zero-containing interval does not show equivalence. The redesigned historical extension is exploratory because predecessor outcomes were already known.

## Architecture

```mermaid
flowchart TD
  A[Original author and Yahoo ETF data] --> B[Validation and fingerprints]
  B --> C[Replication and numerical audit]
  B --> D[Chronological validation]
  D --> E[Freeze source, settings and data]
  E --> F[Expanding and rolling forecasts]
  F --> G[Daily paired losses and bootstrap]
  C --> H[Generated report and figures]
  G --> H
  H --> I[Independent saved-artifact audit]
```

| Module in `src/volatility_research/` | Responsibility |
| --- | --- |
| `common.py`, `data.py` | Configuration, acquisition interfaces, validation, returns and provenance |
| `models.py` | Estimation, GARCH/GJR states, EWMA and independent likelihood/score/covariance |
| `replication.py` | Source comparisons, convention ledger, BIC grid and diagnostics |
| `forecasting.py` | Prior-information forecasts under both estimation windows |
| `evaluation.py`, `inference.py` | Daily losses, metrics, paired blocks and supporting multiplicity treatment |
| `visualization.py`, `reporting.py` | Nine PNGs, findings, Markdown and printable offline HTML |
| `pipeline.py`, `cli.py` | Stages, freezes, commands, manifests and independent audit |

## Deliverables and documentation

- `results/replication/`: source-table comparison, convention audit, BIC grid and covariance evidence.
- `results/validation/` and `results/test/`: forecasts, losses, diagnostics and inference for both specifications.
- `results/figures/`: nine generated research figures.
- `report/research_report_v2.html` and `.md`: reader report with the expanded results conclusion; the original reports are retained for their recorded verification.
- `report/research_report_v3.html` and `.md`: current consolidated report, including Student-t/risk methods, complete score and diagnostic tables, 2026 check and updated conclusion.
- `src/tail_risk_extension/`, `extensions/tail_risk/`, `results/extensions/`: separate implementation, specification, aggregate results, three additional figures and extension evidence.
- `results/audit.json`, `tests.xml`, `runs/`: verification and execution evidence.
- [Literature review](docs/LITERATURE_REVIEW.md), [evidence matrix](docs/literature_matrix.csv), [replication notes](docs/REPLICATION_NOTES.md), [reproduction guide](docs/REPRODUCING.md), [interview guide](docs/INTERVIEW_GUIDE.md), and [contributions](docs/CONTRIBUTIONS.md).

Redundant drafts, predecessor scripts and duplicate outputs were consolidated. Their bytes remain in the verified private `archive/previous-project.zip`. This includes the earlier inconclusive and expanded-history experiments; it is historical context, not new primary evidence. Local archives, personal learning materials and private observations are excluded from Git. They are not required to read the report or run a new study.

## Limits and attribution

Daily squared returns are noisy proxies under a zero-mean approximation. Models are restrictive; providers can revise data; session matching cannot detect common omissions; bootstrap coverage assumes sufficiently stable weak dependence. The two ETFs confound market classification with currencies, sectors, trading hours and fund construction. More dates or a smaller p-value do not establish universal or causal superiority.

Sources include [Engle–Patton (2001)](https://doi.org/10.1088/1469-7688/1/2/305), [Bollerslev (1986)](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf), [Hansen–Lunde (2005)](https://doi.org/10.1002/jae.800), [Patton (2011)](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) and [Künsch (1989)](https://doi.org/10.1214/aos/1176347265). Production estimation uses `arch`; core calculations receive independent numerical checks.

Coding-agent assistance was used for implementation, execution and writing. Applicant review and personal contributions must be documented honestly. No GitHub publication or independent applicant authorship is asserted automatically.

## Reproducibility and validation

The research framework was successfully validated
in fresh Python environments using real financial
market observations.

- 60 passing automated tests.
- 70,932 volatility and tail-risk forecast records.
- 1,328 successful model refits.
- All statistical and execution audits passed.
- No synthetic data substitution.

See the [technical validation report](docs/REPRODUCIBILITY_VALIDATION.md)
for detailed verification evidence and numerical
reproducibility limitations.
