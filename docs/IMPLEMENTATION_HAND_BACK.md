# PROJECT B — IMPLEMENTATION HAND-BACK

Date/time and timezone: 2026-11-22T20:13:28.416868+05:30 (Asia/Calcutta).

Working folder: `Cross-Market Volatility Forecasting/`, within the supplied local stocks workspace. The folder itself is the modified deliverable; nothing has been pushed.

## Original baseline integrity

Baseline source SHA-256 before and after: `ac744c60363fdbd49aa26bba4c542708f29b6564793264c8fe828b0b81cdaf46`. The original source package, config, four original/report-v2 files, data, freeze and historical saved results remain unchanged: **90 protected files verified** by [baseline_manifest.json](../results/extensions/tail_risk/baseline_manifest.json). Original config file SHA-256: `aeba17109c8cb706fd5bb2c8a6a3758692e6a5bd8105e1b978aca1b9e7eeb3d1`; current `aeba17109c8cb706fd5bb2c8a6a3758692e6a5bd8105e1b978aca1b9e7eeb3d1`. The handoff's copied configuration fingerprint is not substituted for the actual file/manifest.

Original baseline tests: 41 passed. Isolated original real-cache replay: all stages and saved-artifact audit passed. Final combined suite: 60 passed, no errors/failures/skips. Read [test XML](../results/extensions/tail_risk/tests.xml), [verification](../results/extensions/tail_risk/verification.json), [command/exit ledger](../results/extensions/tail_risk/execution_summary.json) and [delivery checks](../results/extensions/tail_risk/delivery_checks.json). The ledger records the actual prepared-runtime commands with portable `python` spelling; it does not assert an independently installed machine was tested.

## Implemented scope and evidence

Zero-mean Normal and unit-variance Student-t GARCH(1,1)/GJR(1,1), EWMA-N, HS250, expanding/1,260-session fits, daily states, 21-target refits, 95%/99% VaR and ES, quantile loss, joint FZ0, Kupiec/exact-IID-binomial/Christoffersen diagnostics, fixed paired circular-block uncertainty and a separate real-data 2026 check. No optional phase-4 model search or formal ES coverage test was undertaken.

Core inputs are the unchanged real-provider 2010–2025 cache; targets are 1,003 matching sessions per ETF/model in 2022–2025. Private evidence: `.study-runs/tail-risk-main-20261122-v2/`. Public aggregates: `results/extensions/tail_risk/`. Code/config/data hashes and versions appear in [run_manifest.json](../results/extensions/tail_risk/run_manifest.json). The new package SHA-256 is `b7841b75b59f97a43f3b5f1b42b95ce6de722f4c941cd051110eea56efbb7f9b` and the extension configuration SHA-256 is `2c4e45c57bbd77fc134b2677e689fa8011c4a722d16e339db45ac8ea977f0a20`.

The core produced 48,144 risk rows and 768 converged refits, no fit warnings/failures, no variance floors and no undefined FZ0 scores. Fitted t nu ranged 4.9546–12.2608 across both windows; it was estimated only on prior refit histories. All original Gaussian variance paths matched within rtol=1e-9, atol=1e-10, on 6,018 rows per window. The original isolated replay's audit checked its complete generated artifacts.

VaR exception definition: **-return > VaR**, strict, with returns/thresholds in percentage points and variances in percentage-points squared. Normal and standardized-t ES use analytic formulas checked against independent numerical integration. HS ES integrates the inverse empirical CDF with fractional boundary weight. FZ0 is a proper joint VaR/ES score on the implemented positive-loss domain; it is not a formal ES test. Model-specific exception-date severity averages are descriptive only. Undefined independence/CC cases are explicit nulls with reasons; sparse-tail and IID/asymptotic caveats remain visible.

## Core comparison numbers

Expanding GJR-t minus GJR-N 95% VaR quantile-loss effect, block length 20, 9,999 draws, seed 20261122:

| Estimand | Estimate | 95% basic interval | Bootstrap p |
| --- | --- | --- | --- |
| SPY | +0.000625364 | [-0.000458531, 0.001692799] | 0.2588 |
| EEM | -0.000277842 | [-0.000731721, 0.000190005] | 0.2276 |
| equal_weight_mean | +0.000173761 | [-0.000404554, 0.000754752] | 0.5670 |

Only the equal-weight mean is designated primary; within-market rows are exploratory. Negative favors t. The primary interval includes zero (p=.5670), so a Student-t improvement is not established. The rolling equal-weight mean is -.000622924, interval [-.001491167, .000448835], p=.2168. All fixed block/window primary-effect sensitivities include zero. Original cross-market QLIKE inference and partial exact paper replication are retained.

## Separate 2026 results

Acquisition and both window audits passed: **224 matched sessions**, 2026-01-02–2026-11-20, as of 2026-11-22. New vintage and download metadata: [acquisition.json](../results/extensions/tail_risk_2026/acquisition.json). Original-history returns changed slightly on the refreshed extract; the maximum absolute change was 0.000145204 percentage points. The original cache was not edited.

The analogous expanding 95% score effect is +.000418449, interval [-.000872531, .001703825], p=.5058. Every 2026 comparison is exploratory and retrospective. Expected 99% exceptions are only 2.24 per model/ETF. Detailed model/market scores and separate provenance remain under `results/extensions/tail_risk_2026/`; private raw/forecast evidence is `.study-runs/tail-risk-2026-20261122/`.

## Audit scope and documentation

Saved risks, target dates/returns, previous-information dates, training lengths, held nu, package one-step variance, between-refit states, independent return-sign quantile/FZ0 expressions, distribution quantiles and tail moments, empirical boundary integration and rebuilt summary/backtest fields passed. Coverage LRs also have independent hand-likelihood tests; read-back alone is not a second independent implementation. For nu>150, independent audit quadrature avoids an arch partial-moment Gamma-ratio overflow without changing the forecast model. The 19 new tests include synthetic integration, mathematical boundaries and refit-target perturbation; real runs supply empirical evidence.

Added: `src/tail_risk_extension/`, `tests/test_tail_risk.py`, `extensions/tail_risk/config.json`, three public extension scripts, `results/extensions/` summaries/evidence/figures, [extension protocol](EXTENSION_PROTOCOL.md), [extension guide](EXTENSION_GUIDE.md), [contribution disclosure](EXTENSION_CONTRIBUTIONS.md), this handback, consolidated report v3 and separately named numerical brief. The [public-file inventory](PUBLIC_FILES.txt) lists the reviewable package.

Edited: root README/ignore rules; reproduction, verification, execution, contribution and interview guides; personal tutorial authoring/index/pages/instructions. Five new lessons cover Student-t, VaR/ES, risk evaluation, code/reproduction and the overall conclusion. The tutorial has 25 pages plus index, 121 knowledge checks and retained offline dark mode. Earlier lessons are marked historical. No Python resides in tutorial/.

Current conclusion: [report version 3](../report/research_report_v3.html), [Markdown report](../report/research_report_v3.md), [extension numerical brief](../report/research_extension_tail_risk.md), [short findings](../results/extensions/tail_risk/FINDINGS.md), and personal lesson 25. Three new figures show risks/exception timelines, exception rates and paired score intervals. Original nine figures remain intact.

## Remaining limits and publication

No remaining core implementation phase is proposed as completed work. The empirical primary finding is inconclusive. Provider availability, a fresh-machine installation and independent applicant review remain unverified; a new-vintage run was exercised locally, with its outputs kept separate. The delivered original-byte cache is required for exact replay. A public clone can download real new data using the documented launchers, with possible revised results. The archive backup was ZIP-integrity checked.

`.gitignore` excludes tutorials and their authoring, `.study-runs/`, private archives/caches, runtime and observation-level forecasts/losses/risks. The reviewed public inventory uses relative paths and excludes those materials. Git itself was unavailable, so no real git staging/ignore-engine check, commit, remote setup, push, deployment or sharing change was performed. Review the actual staging list when publishing. Data come from public author/provider interfaces; raw third-party observations are not included in the public inventory, and no redistribution-license assurance is inferred.

Owner-reviewed personal contribution: **not established by this session**. The owner supplied direction/specification and authorized this work. Coding-agent assistance performed implementation, execution and writing. Do not claim independent applicant authorship or papers read without a dated personal record. See [EXTENSION_CONTRIBUTIONS.md](EXTENSION_CONTRIBUTIONS.md).
