# Tail-risk extension: executed findings

22 November 2026. 60 tests passed; original-cache replay and extension audits passed; 90 original files retain their hashes.

Primary expanding GJR-t minus GJR-N 95% VaR quantile loss, equal weight SPY/EEM: **+0.000173761; 95% basic CI [-0.000404554, 0.000754752]; p = 0.5670**. The analysis does not establish a difference in average loss between Student-t and Normal GJR. Rolling sensitivity: -0.000622924; 95% basic CI [-0.001491167, 0.000448835]; p = 0.2168. Negative would favor t. These are retrospective comparisons, not independent confirmation.

Core evidence: 48,144 risk rows, 768 converged refits, no fit warnings/failures or undefined scores. Separate 2026 check: passed, latest actual session 2026-11-20, 224 paired dates. Read the [consolidated report](../../../report/research_report_v3.html), [guide](../../../docs/EXTENSION_GUIDE.md), and per-window CSVs. FZ0 compares joint forecasts; no formal ES coverage test is claimed. Original findings are unchanged.
