# Reproduction and independent checks

For the completed Student-t, VaR/ES and separate 2026 extension, use [EXTENSION_GUIDE.md](EXTENSION_GUIDE.md). It covers exact-private-cache replay, explicit new-vintage runs from a public clone, output locations, and rebuilding the current version-3 reader report. The original-study instructions below retain their original scope and freeze.

Install Python 3.12 and the dependencies using the root README. From the repository root, run:

```powershell
python scripts/run_new_study.py
```

The launcher creates a fresh `.study-runs/<UTC timestamp>/` directory, copies the configuration and reference targets, then executes preparation, replication, validation, freezing, evaluation, reporting and audit there. Its new freeze belongs to that run's own data/provenance. Published results and freezes stay intact. An existing output directory is refused.

Network/provider access is needed to download missing real observations. For an exact cached-input rerun on the prepared machine, `--use-cache` copies the original private raw observations and provenance into a new study. No published results, processed returns or freeze are copied. Example:

```powershell
& '..\.tools\python\python.exe' scripts/run_new_study.py --use-cache
```

Use the printed output directory to inspect the generated report, forecasts and audit. For individual stages, use `python -m volatility_research.cli ACTION --root PATH_TO_NEW_STUDY`, where ACTION is `prepare`, `replicate`, `validate`, `freeze`, `evaluate`, `report` or `audit`. Retain a run's cache and use that same root to audit or repeat its frozen procedure.

## Data

`prepare` uses validated private files if available and downloads missing public inputs otherwise. Original author observations retain repeating prices and zero returns. Yahoo inputs explicitly use Adj Close, with automatic adjustment and repair disabled. Provider files/provenance are fingerprinted. ETF calendars must match exactly; prices are never filled or silently intersected. Endpoints and return recomputation are checked.

`download` requests a new vintage and refuses to replace a frozen study. Use a separate project copy for new data/settings. Provider failure is an error, never permission to fabricate empirical data. Raw and daily derived observations are ignored by Git; review applicable terms before redistribution.

## Replication

`replicate` produces a moments comparison, sixteen-fit convention ledger, ten-model BIC grid, independent filter/covariance evidence, residual diagnostics and five explanatory figures. Read `REPLICATION_NOTES.md` before claiming exact reproduction. Reference and computed values occupy different columns.

## Chronology and freeze

`validate` forecasts 2019–2021 under expanding and 1,260-session rolling parameter windows. Both estimated models use only prior returns and update state every session. `freeze` checks both validation stages and fingerprints source, parsed configuration, data/provenance and reference targets. `evaluate` refuses changed fingerprints and scores 2022–2025. These outcomes were examined in predecessor work; the extension is retrospective and the freeze is an integrity check, not external preregistration.

The sole primary contrast compares mean GJR-minus-GARCH QLIKE differentials across EEM and SPY. EWMA is context. Block lengths, draws, seed and the window check are fixed. Do not modify them after inspection and retain only favorable significance.

## Report and audit

`report` creates Markdown, printable offline HTML and four forecast figures. Open `report/research_report.html` locally and use the browser print dialog for PDF if desired. There is no external JavaScript dependency.

`audit` independently recalculates losses, targets, paired differences and point estimates. It checks chronology, complete dates, training lengths, between-fit sign/state recursion, positivity, matching EWMA robustness paths, freeze timing, fingerprints and report completeness. Evidence is `results/audit.json`.

Run `python -m pytest -q` for arithmetic, original-file schema, GJR signs/means, symmetric special case, independent scores versus finite differences, package-filter equivalence, constraints, chronology, future perturbations at refits, bootstrap pairing/dependence, reproducibility, freeze tampering and report-generation checks. Synthetic outputs remain in temporary test directories and are not findings.

## Historical archive and limits

The private `archive/previous-project.zip` preserves predecessor code/results and drafts. Its manifest records entry hashes and the ZIP fingerprint. Extract it to a different folder to inspect history; do not mix old configurations with current source. The archive contains private observations and is ignored by Git.

Historical software/presample conventions and several reference uncertainty values remain unresolved. Provider revisions, shared calendar omissions and a true prospective holdout remain limitations. The isolated-run launcher is checked locally with the original real-data cache. A fresh standard virtual environment and provider download were validated on 29 November 2026; see [technical validation](REPRODUCIBILITY_VALIDATION.md). Observed original study evidence and release-workflow checks are recorded separately; a working isolation mechanism is not a guarantee of future provider availability.
