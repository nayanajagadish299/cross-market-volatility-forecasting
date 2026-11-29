# Tail-risk extension: scope and contributions

## Research contribution

The extension evaluates standardized Student-t GARCH/GJR, Gaussian benchmarks and historical simulation across SPY and EEM. It adds 95% and 99% VaR and Expected Shortfall, coverage and independence diagnostics, quantile loss, joint FZ0 scoring, paired block-bootstrap inference and a separate retrospective 2026 analysis.

The research owner specified the extension direction and subsequently executed and validated both historical and fresh-data workflows, including the numerical reproducibility investigation and GitHub-based clean-environment execution on 29 November 2026. See [technical validation](REPRODUCIBILITY_VALIDATION.md) for the verified scope.

The project uses established statistical methods and `arch` for production estimation; the contribution is empirical implementation and evaluation rather than new theory. The primary Student-t comparison remains inconclusive. FZ0 is a joint forecast score, not a formal Expected Shortfall coverage test.

For the development-assistance and individual-contribution record, see [research contributions and attribution](CONTRIBUTIONS.md). For full findings, see [the consolidated report](../report/research_report_v3.md) and [extension findings](../results/extensions/tail_risk/FINDINGS.md).
