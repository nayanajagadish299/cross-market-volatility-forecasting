# Reproducibility and Technical Validation

## Validation overview

The research framework was validated using isolated
Python environments, frozen research inputs and fresh
financial market data.

Validation date: 29 November 2026
Verified research commit: 9a8db2e

## Environment and testing

- Python 3.12
- Version-pinned dependencies
- 60 of 60 automated tests passed
- No broken package requirements
- All seven baseline research stages completed

## Research execution results

| Research component | Forecast records | Model refits |
| --- | ---: | ---: |
| Historical volatility forecasting | 12,036 | 384 |
| Historical tail-risk extension | 48,144 | 768 |
| 2026 tail-risk analysis | 10,752 | 176 |
| Total | 70,932 | 1,328 |

All statistical and execution audits passed.
No model warnings, variance-floor activations or
synthetic data substitutions were recorded.

## Numerical consistency

All 90 protected original research files were verified.
The fresh repository environment verified all 67
available protected files.

The strict cross-environment QLIKE equality check
identified small numerical differences. The largest
observed absolute expanding-window baseline QLIKE
difference was 2.643e-9.

Subsequent within-environment comparison confirmed
identical Gaussian variance values across all 12,036
matched forecasts.

No model implementations or numerical tolerances
were changed.

The primary tail-risk conclusion remained consistent
at the reported precision, with p-value 0.567.

## Fresh-data validation

The 2026 analysis successfully acquired real financial
market observations covering 224 matched trading
sessions from 2 January to 20 November 2026.

Both expanding and rolling estimation audits passed.
Provider revisions were recorded separately.

## Reproducibility limitations

Successful fresh-data execution does not establish
exact numerical equality with the frozen research
vintage. Numerical optimization and provider data
revisions can affect reproduced estimates.

These checks establish computational reproducibility,
not independent external replication or prospective
validation.

## Final status

- Automated testing: PASSED
- Baseline research execution: PASSED
- Historical tail-risk extension: PASSED
- Fresh-data 2026 analysis: PASSED
- Clean-environment execution: PASSED
- Statistical and execution audits: PASSED
- Exact cross-environment equality: NOT ESTABLISHED
