# Student-t and tail-risk extension: reader and run guide

The extension is implemented and was executed on real observations on 22 November 2026. Read [report version 3](../report/research_report_v3.html) or its [Markdown copy](../report/research_report_v3.md). The [short extension findings](../results/extensions/tail_risk/FINDINGS.md) provide the main result. The original report, version 2, data, source, freeze and results remain preserved. The personal tutorial index adds lessons 21–25 and an updated conclusion; it stays excluded from GitHub.

## Result

The designated primary effect is the equal-weight SPY/EEM mean of expanding-window GJR-t minus GJR-N **95% VaR quantile losses**, on 1,003 matched dates in 2022–2025. Estimate **+0.000173761**, 95% basic paired block interval **[-0.000404554, +0.000754752]**, p=**0.5670**. Negative would favor t. This does not establish an improvement, infer equivalence, or overturn the original inconclusive cross-market QLIKE contrast. The fixed rolling sensitivity also includes zero.

The separate 2026 historical check successfully retrieved **224 matched sessions, 2 January–20 November 2026**, as of 22 November. The analogous expanding effect is +0.000418449, interval [-0.000872531, +0.001703825], p=.5058. Every 2026 comparison is exploratory. The extraction revised some prior adjusted returns slightly; revisions are recorded rather than written over the original inputs. See [acquisition](../results/extensions/tail_risk_2026/acquisition.json).

## What is included?

| Component | Implementation |
| --- | --- |
| Procedures | Zero-mean GARCH-N, GJR-N, GARCH-t, GJR-t; EWMA with a Normal mapping; HS250 |
| Innovation scale | Student-t standardized to variance one, nu>2; nu jointly fitted using prior observations |
| Forecast timing | Every target uses only earlier returns; 21-target refits and daily variance updates |
| Histories | Expanding and 1,260-prior-session rolling fits; HS always uses 250 prior returns |
| Risk measures | One-day 95%/99% loss VaR and ES; empirical inverse-CDF quantile with fractional-boundary ES |
| Scores | Quantile/pinball loss, joint FZ0, QLIKE and variance RMSE where a variance forecast exists |
| Coverage diagnostics | Kupiec, exact IID binomial, Christoffersen independence/conditional coverage and saved transition counts |
| Inference | Paired circular blocks, lengths 20/10/40, 9,999 draws, seed 20261122, basic 95% intervals |
| Verification | Combined 60-test suite, original replay, independent risk/score read-back and exact Gaussian-path comparison within tolerance |

FZ0 is a joint VaR/ES score, **not a formal ES coverage test**. No Acerbi–Szekely implementation is claimed. Diagnostic p-values and secondary comparisons are exploratory/unadjusted. “Equal weight” averages forecast scores; this is not a portfolio simulation. The protocol predates extension scoring but is retrospective: [fixed design](EXTENSION_PROTOCOL.md).

## Setup

Use Python 3.12 in the project root. In Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
```

The existing dependency lock already includes all required packages. In the prepared local workspace, `& '..\.tools\python\python.exe'` can replace `.\.venv\Scripts\python.exe`. That runtime remains outside the repository. Fresh-environment installation and provider acquisition were subsequently validated on 29 November 2026; see [technical validation](REPRODUCIBILITY_VALIDATION.md).

## Exact-cache replay

If the original private `data/raw/` and `data/processed/` files are available unchanged:

```powershell
.\.venv\Scripts\python.exe scripts/run_tail_risk_extension.py
```

This creates a new `.study-runs/tail-risk-<UTC timestamp>/`. Use `--output .study-runs/UNUSED_NAME` for a chosen new location. Existing run destinations are refused. The launcher checks original-file fingerprints and matches all Gaussian forecast variances to the original study. New core aggregates go under `results/extensions/tail_risk/`; original results are never replaced. Detailed forecasts and refit records stay private in the new run.

To reproduce the original package in a separate study:

```powershell
.\.venv\Scripts\python.exe scripts/run_new_study.py --use-cache
```

Do not run the original frozen `all` command against the delivered project root with changed data/configuration. Use the isolated launchers.

## Public clone or a new provider extract

Observation caches are deliberately excluded from GitHub. First acquire and validate a new study vintage:

```powershell
.\.venv\Scripts\python.exe scripts/run_new_study.py
```

Use the actual printed directory in place of `NEW_RUN`:

```powershell
.\.venv\Scripts\python.exe scripts/run_tail_risk_extension.py --data-root .study-runs/NEW_RUN --new-vintage
```

This explicitly skips the claim of equality to the original private forecasts, verifies present protected original files, and records its own input hashes. Deliberately excluded missing private artifacts are not counted as verified. All new-vintage extension results stay in its isolated output directory, so the delivered core summaries remain intact. Provider revisions can change numerical results. Do not copy a new vintage into the original cache or silently use the original freeze with new observations.

Network access is required. A managed HTTPS proxy may require trusted roots exported using the existing `scripts/Export-WindowsTrust.ps1`; TLS verification stays enabled. Failed downloads do not create synthetic empirical data. Public provider availability is not guaranteed.

## Separate 2026 historical check

```powershell
.\.venv\Scripts\python.exe scripts/run_2026_risk_check.py --as-of 2026-11-22
```

The inclusive date must be an elapsed date in 2026. The script acquires from 2010 through that cutoff, validates actual coverage and matched calendars without filling/intersecting, checks prior-vintage revisions when the original cache exists, and then scores only 2026. It writes separate `results/extensions/tail_risk_2026/` aggregates and an acquisition record. Failed requests/checks retain an error record and return a nonzero exit code. The successful delivered run ends on the latest actually retrieved session, 20 November, rather than inventing weekend observations.

Rerunning this command can refresh the separate 2026 summary folder; its detailed preceding run remains under `.study-runs/`. Preserve a copy before replacing reviewed summaries, and rebuild the reader report if deliberately changing the delivered evidence. This run is historical and exploratory, not prospective.

## Rebuild this delivery's report and tutorial

From the complete local folder, with the delivered private run and passing test evidence:

```powershell
.\.venv\Scripts\python.exe scripts/build_extension_report.py --run .study-runs/tail-risk-main-20261122-v2
.\.venv\Scripts\python.exe scripts/tutorial_builder/build.py
```

The first command requires the matching extension source, passed original replay, passed audits, matching public/private tables and passing `.study-runs/tail-extension-tests.xml`. It creates `report/research_report_v3.{html,md}`, three new figures, reader summary, findings and verification metadata. It leaves report versions 1/2 unchanged. It is a delivery-evidence renderer, not a replacement for a fresh run's validation. The second command builds the personal 25-lesson book, whose historical-source guard still protects lessons 1–20. Public readers do not need tutorial authoring files or the private report-builder inputs to inspect the saved report or execute a new study.

## Output map

| Location | What to read |
| --- | --- |
| `report/research_report_v3.html` / `.md` | Complete current report, extension first and historical study retained below |
| `results/extensions/tail_risk/FINDINGS.md` | Short executed conclusion |
| `results/extensions/tail_risk/{expanding,rolling}/summary.csv` | Counts, rates, LRs, diagnostic p-values, transition counts, scores, risks and variance metrics |
| `results/extensions/tail_risk/tail_diagnostics.csv` | Descriptive severity on each model's exception dates; not an ES calibration test |
| Same directories, `inference.csv` | All fixed score/family/ETF/block comparisons with uncertainty and role labels |
| Same directories, `audit.json`, `fit_summary.json` | Check categories, row/refit counts, warnings, nu range |
| `results/extensions/tail_risk/{run_manifest,verification,reader_summary}.json` | Provenance, environment, verification and reader data |
| `results/extensions/tail_risk/tests.xml` | Combined executed 60-test evidence |
| `results/extensions/tail_risk/figures/` | Three extension figures; original nine remain separate |
| `results/extensions/tail_risk_2026/` | Separate acquisition metadata, targets, vintages and per-window risk results |
| `.study-runs/tail-risk-main-20261122-v2/` | Private core `frozen_extension.json`, risk_predictions.csv and fit_diagnostics.json |
| `.study-runs/tail-risk-2026-20261122/` | Private refreshed data/provenance and 2026 risk evidence |
| `archive/before-tail-risk-extension.zip` | Verified private backup of earlier reports and teaching resources |

Null independence/conditional-coverage values have an explicit reason in `diagnostic_status`; missing HS variance scores indicate that this benchmark has no variance forecast, not a numerical zero. Sparse-hit flags and undefined FZ0 counts remain visible. Two risk levels repeat the underlying variance path and do not add independent dates.

## Verification and limits

The original isolated replay passed, all 60 tests passed, and the core produced 48,144 risk rows and 768 successful refits across two windows. Original Gaussian paths matched all 6,018 variances per window within tolerance. The 90 protected original files match their fingerprints. No core fit warnings/failures, variance floors or undefined FZ0 scores occurred. The separate 2026 run and both audits passed. Full evidence is in [verification.json](../results/extensions/tail_risk/verification.json).

The explicit new-vintage launcher was also exercised locally against the refreshed validated extract, with new results kept private. The final delivery check found no broken links across 27 HTML documents, 1,406 local HTML links/assets and all checked Markdown links. The tutorial index in light mode, updated conclusion in dark mode, consolidated report and risk figures were visually inspected. See [delivery checks](../results/extensions/tail_risk/delivery_checks.json) and [the historical extension release record](IMPLEMENTATION_HAND_BACK.md).

Independent threshold checks use arch standardized quantiles/partial moments and separate SciPy tail integration for nu>150, avoiding an arch Gamma-ratio overflow in that numerical corner. Empirical integration and return-sign scores are checked separately. Summary backtests are rebuilt with the implementation; hand-likelihood tests supply independent arithmetic checks. Tests and tutorial examples may use synthetic numbers; empirical tables do not.

Two ETFs, historical design choices, noisy squared-return variance proxies, estimated distributions, sparse tails, provider revisions and block-bootstrap assumptions limit generalization. Large diagnostic p-values do not certify a model. Original numerical replication remains partial. No trading profits, causal development effect, untouched holdout or formal ES coverage pass is established. Development attribution and documented individual contributions are recorded in [research contributions](CONTRIBUTIONS.md).

## Method sources

- [Bollerslev (1986)](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf): GARCH.
- [arch StudentsT](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.StudentsT.html) and [SciPy t](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.t.html): unit-variance versus ordinary t conventions and quantiles.
- [Christoffersen (1998)](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf): interval-forecast coverage and independence.
- [Patton, Ziegel and Chen](https://arxiv.org/abs/1707.05108): joint VaR/ES forecasting and scoring; only the established scoring framework is used here.
- [Künsch (1989)](https://doi.org/10.1214/aos/1176347265): block resampling for dependent observations.

These are established methods. The contribution is their tested, documented implementation and bounded empirical comparison in this project.
