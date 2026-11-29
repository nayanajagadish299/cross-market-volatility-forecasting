# Research contributions and attribution

## Research scope

The project examines cross-market volatility dynamics and downside-risk forecasting through replication, financial econometrics and empirical evaluation. The research owner supplied the research direction, initial brief, reference paper and requested replication and extensions.

The project applies established ARCH/GARCH, GJR, EWMA, quasi-likelihood, sandwich covariance, QLIKE, BIC, residual diagnostics and block-bootstrap methods. No new statistical theory is claimed. The literature and method sources are documented in the [literature review](LITERATURE_REVIEW.md) and [extension protocol](EXTENSION_PROTOCOL.md).

## Documented personal contributions

On 29 November 2026, the research owner personally executed the baseline and tail-risk pipelines, verified numerical outputs and protected-file integrity, investigated cross-environment differences, validated fresh-data execution, managed Git version control and repository upload, and repeated execution in a clean environment. The resulting evidence is recorded in [technical validation](REPRODUCIBILITY_VALIDATION.md).

The owner reports undertaking the project with AI assistance. AI-assisted tools supported code development, implementation, debugging, testing, execution and documentation. The recorded evidence distinguishes these activities from independently verified individual code authorship, mathematical derivations or literature reading; no such claims are inferred solely from successful execution.

## Technical attribution

`arch` supplies production estimation; NumPy, pandas, SciPy and statsmodels support numerical operations and diagnostics; Matplotlib renders figures; yfinance retrieves Yahoo observations; PyYAML reads configuration; pytest executes tests. The framework controls chronological estimation, checks likelihood, score and covariance arithmetic, retains numerical discrepancies and computes paired uncertainty.

The [extension contribution record](EXTENSION_CONTRIBUTIONS.md) documents the Student-t and downside-risk scope. Conclusions derive from actual observed data; synthetic inputs are confined to tests. Original research artifacts and their recorded fingerprints are preserved.
