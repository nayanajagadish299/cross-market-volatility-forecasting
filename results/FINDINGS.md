# Verified findings

This is a retrospective exploratory comparison, not a pristine confirmatory test.

Primary GJR-minus-GARCH cross-market QLIKE contrast: **0.020593**, 95% CI **[-0.011532, 0.052791]**, p=**0.2052**, n=1003 dates per ETF. The primary interval includes zero; this experiment does not establish a cross-market difference and does not demonstrate equivalence.

Rolling-window contrast: **0.009438**, 95% CI **[-0.018783, 0.038494]**, p=**0.5072**.

The original-paper audit matched 4/22 reference quantities at printed precision. An independent filter and robust covariance agree with the modern package, but exact published parameters and significance were not fully reproduced. This limitation is retained explicitly.

See [the report](../report/research_report.html), replication tables and bootstrap sensitivity CSVs. Negative within-market loss differences favor GJR; a negative cross-market contrast means a more favorable GJR differential for EEM. No equivalence or causal market-development claim follows.
