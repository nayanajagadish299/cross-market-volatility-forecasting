# Execution and cleanup record

## Extension delivery, 22 November 2026

Before scoring, preserved the prior reports/tutorial authoring in verified `archive/before-tail-risk-extension.zip` and fingerprinted 90 original source/data/result/report/config/archive files. The original 41-test suite passed and `scripts/run_new_study.py --use-cache --output .study-runs/tail-risk-baseline-20261122` replayed all stages with a passing artifact audit.

Implemented the separate Student-t/risk package and protocol. Focused tests exposed and corrected a saved-index naming mismatch and a high-nu overflow in the independent arch partial-moment oracle; the latter now uses numerical tail quadrature above nu=150. Corrected the launcher's Matplotlib-cache initialization so it does not create a requested run directory before the no-overwrite guard. Initial failed test/launch attempts remain private, distinct from the final passing evidence.

The final full suite passed 60 tests with zero failures/errors/skips (17.12 seconds). The core real-cache extension completed in `.study-runs/tail-risk-main-20261122-v2`, with both audits passed, 48,144 risk rows and 768 converged refits. All Gaussian variance forecasts matched the original saved paths within tolerance; all 90 protected original files retained their hashes. Exact test XML is published under `results/extensions/tail_risk/tests.xml`.

The separate real-provider download and check completed in `.study-runs/tail-risk-2026-20261122`, covering 224 matched 2026 sessions through 20 November. Its own freeze, provider metadata, small prior-vintage revisions, forecast evidence and both audits were retained; public aggregates live under `results/extensions/tail_risk_2026/`. No 2026 comparison is primary or prospective.

Generated consolidated report version 3, three extension figures, aggregate tables/findings and new tutorial chapters 21–25. Original reports/source/results were preserved. See [extension evidence](../results/extensions/tail_risk/verification.json) and [run guide](EXTENSION_GUIDE.md). At that date, publication and fresh-environment installation had not occurred. Both repository upload and fresh-environment execution were subsequently performed on 29 November 2026; see [technical validation](REPRODUCIBILITY_VALIDATION.md).

This record concerns the final Engle-Patton/GJR project. Earlier historical/EWMA/GARCH studies and their larger-history follow-up are preserved in `archive/previous-project.zip`. They are not presented as independent evidence for the redesigned historical question.

The original author file and cached real ETF histories were validated; no empirical outcomes use synthetic inputs. A first implementation syntax error was corrected before the successful test and empirical runs. The completed audit retains all sixteen convention fits and unresolved differences from the printed paper.

## Executed stages

The staged initial execution prepared data, completed replication and numerical checks, validated both parameter windows, and wrote the freeze at `2026-11-19T15:12:19.927601+00:00` before the first new GJR evaluation. Individual commands and versions are retained in `results/runs/`. The local freeze records source/data/settings integrity; historical outcomes were already known, so it does not establish external preregistration or a prospective holdout.

After cleanup, the editable package was updated from version 0.1.0 to 0.2.0 using `pip install -e . --no-deps --no-build-isolation`. The installed module's help executed successfully. Default `pytest` discovery then passed all 37 tests with zero skips. The documented full command ran from `2026-11-19T15:22:11.577865+00:00` to `2026-11-19T15:23:44.453722+00:00`, completing preparation, replication, validation, freeze checking, evaluation, reporting and audit. The source and parsed design hashes remained unchanged. Repeated stages overwrite their output timestamps while the original freeze is retained; its original validation-stage hashes describe the first validation pass, not the later regenerated timestamped stage files.

## Final empirical outputs

Each window produced 6,018 final forecasts across three models and two ETFs, with 192 successful GARCH/GJR refits. In total there are 12,036 forecasts and 384 estimated-model refits, with zero recorded warnings or floor activations. Each validation window covered 757 dates and produced 4,542 forecasts. Original-data replication used 3,130 returns, sixteen convention fits and ten BIC candidates. The report includes nine generated figures.

Expanding-window cross-market contrast: 0.020593, 95% interval [-0.011532, 0.052791], p=0.2052. Rolling-window contrast: 0.009438, interval [-0.018783, 0.038494], p=0.5072. Neither interval excludes zero. Exact paper reproduction remains partial, including materially different robust uncertainty for asymmetry.

## Removed material and preserved history

Before removing predecessors, every one of the 166 archived entries was decompressed and compared with its recorded SHA-256. The ZIP fingerprint was verified again immediately before deletion. Cleanup resolved absolute paths and checked that all targets stayed inside this project. `archive/cleanup.json` records the removal list and test-directory promotion.

Removed material includes the superseded `volatility_project` source, its old tests, research drafts, duplicated old evaluation/exploration outputs, the separate expanded-history folder, obsolete notebooks/scripts and duplicate root documentation. Final source remains in `src/volatility_research/`; final tests are in `tests/`; supporting guides are consolidated in `docs/`. The author dataset, ETF cache, active configuration, frozen design, completed results and prepared runtime are retained. Temporary test output and bytecode caches were removed after verification. The archive contains private data and is excluded from Git.

[Verification details](VERIFICATION.md), [research report](../report/research_report.html), [findings](../results/FINDINGS.md) and [reproduction instructions](REPRODUCING.md) provide the final evidence and commands.
