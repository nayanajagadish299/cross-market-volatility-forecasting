# Second-machine reproduction

## Reproduction date
29 November 2026

## Environment
- Windows
- Python 3.12.2
- Dependencies installed from requirements-lock.txt
- No broken package requirements

## Verification results
- 60 of 60 unit tests passed in 25.72 seconds.
- Original research pipeline passed all seven stages.
- 12,036 original volatility forecasts reproduced.
- 384 original model refits completed.
- 48,144 tail-risk forecasts generated.
- 768 tail-risk model refits completed.
- Both tail-risk internal audits passed.
- All 90 protected original files verified.
- Original and extension source fingerprints remained unchanged.

## Numerical reproducibility
The strict cross-machine QLIKE comparison failed due to
small numerical differences. The largest observed absolute
expanding-window baseline QLIKE difference was 2.643e-9.

An isolated extension run retained internal statistical
audits without enforcing the original-machine equality gate.

A separate comparison against the locally reproduced baseline
showed identical Gaussian variance values across all 12,036
matched forecasts.

No numerical tolerances or model implementations were changed.

The primary research conclusion was reproduced at the reported
precision, with p-value 0.567.

## 2026 fresh-data reproduction
- Real provider observations retrieved successfully.
- 224 matched trading sessions.
- Coverage: 2 January to 20 November 2026.
- 10,752 risk forecasts across both estimation windows.
- 176 successful model refits.
- Zero model warnings or variance-floor activations.
- Both internal audits passed.
- No synthetic data substitution.
- Provider revisions were recorded separately.

## Conclusion
Second-machine execution and internal audits passed.
Strict cross-machine numerical equality was not established.

Clean GitHub clone reproduction remains a separate check.
Original release evidence and reproduction evidence are
preserved separately.
