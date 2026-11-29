# Contributions and attribution

The user supplied the research direction, initial brief, linked paper and request for replication plus extensions. ARCH/GARCH, GJR, EWMA, quasi-likelihood, sandwich covariance, QLIKE, BIC, residual tests and block bootstrap are established methods credited to their literature. No new model or statistical theory is claimed.

`arch` supplies production estimation. NumPy, pandas, SciPy and statsmodels supply numerical operations and diagnostics; Matplotlib renders figures; yfinance retrieves Yahoo observations; PyYAML reads configuration; pytest executes tests. The project controls causal fitting/state updates, independently checks likelihood/score/covariance arithmetic, retains numerical discrepancies, computes paired uncertainty and generates auditable reports.

A coding agent prepared code, literature materials, tests, execution and documentation with the user's authorization. Predecessor work is preserved in a verified private archive. Conclusions derive from executed observations and are qualified in the report; synthetic inputs are confined to tests.

No independently completed applicant review, code, reading or reproduction is asserted automatically. Before using this project in applications, record dated personal contributions: papers read, calculations checked, pipeline reruns, thoughtful modifications and interpretations personally written. Explain the numerical differences and why fitted asymmetry need not improve forecasts.

Do not claim independently written code or exact paper replication without evidence. Preserve the assistance disclosure and distinguish project-specific implementation from independent applicant authorship.

## Student-t and downside-risk extension, 22 November 2026

At the user's request, a coding agent implemented and executed a separate package for standardized Student-t GARCH/GJR, analytical and historical-simulation VaR/ES, coverage/independence diagnostics, quantile and joint FZ0 scores, paired inference, a separate real-provider 2026 check, and report/tutorial updates. All are established methods; this is an implementation and empirical-evaluation contribution, not new statistical theory. No formal ES coverage test is claimed. The primary comparison remained inconclusive, and the original study was preserved.

The combined suite passed 60 tests. Real-data execution, fingerprints, independent formula checks and limitations are documented in [the extension guide](EXTENSION_GUIDE.md) and [verification evidence](../results/extensions/tail_risk/verification.json). Applicant review, independent code authorship and new personal research work are not inferred from that execution. Keep a dated personal record of any subsequent reading, derivations, reruns and modifications.

## Research owner validation and publication — 29 November 2026

The research owner personally executed the research
pipelines, verified model outputs, investigated numerical
reproducibility differences, validated fresh-data execution,
managed version control and verified clean-environment
reproducibility.

All 60 automated tests and research execution audits passed.

The validation evidence is documented in
REPRODUCIBILITY_VALIDATION.md.

