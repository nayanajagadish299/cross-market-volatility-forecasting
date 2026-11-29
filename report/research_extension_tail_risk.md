# Student-t and tail-risk extension: numerical brief

Executed 22 November 2026. The complete report is [research_report_v3.html](research_report_v3.html), with a [Markdown copy](research_report_v3.md). This brief supplies the separately named extension handoff report; original reports remain unchanged.

Primary expanding GJR-t minus GJR-N 95% VaR quantile loss, equal-weight SPY/EEM on 1,003 paired 2022–2025 targets: **+0.000173761; 95% basic CI [-0.000404554, 0.000754752]; p = 0.5670**. The analysis does not establish a difference in average loss between Student-t and Normal GJR. Rolling sensitivity: -0.000622924; 95% basic CI [-0.001491167, 0.000448835]; p = 0.2168. Negative favors t; a zero-containing interval does not establish equivalence. Original numerical replication remains partial and the original cross-market contrast remains inconclusive.

| Window | Block | Estimate | 95% low | 95% high | p | Role |
| --- | --- | --- | --- | --- | --- | --- |
| expanding | 20 | 0.000173761 | -0.000404554 | 0.000754752 | 0.567 | primary |
| expanding | 10 | 0.000173761 | -0.000426865 | 0.000771911 | 0.5656 | exploratory/sensitivity |
| expanding | 40 | 0.000173761 | -0.000412163 | 0.000762139 | 0.5654 | exploratory/sensitivity |
| rolling | 20 | -0.000622924 | -0.00149117 | 0.000448835 | 0.2168 | exploratory/sensitivity |
| rolling | 10 | -0.000622924 | -0.00154856 | 0.000555522 | 0.2474 | exploratory/sensitivity |
| rolling | 40 | -0.000622924 | -0.00149203 | 0.000593321 | 0.26 | exploratory/sensitivity |

The separate 2026 real-provider check passed, covering 224 matched sessions through 2026-11-20. It is retrospective and all its comparisons are exploratory. Full model/market scores, exception counts, likelihood diagnostics, joint FZ0, descriptive tail severity and separately dated 2026 results are in the consolidated report and [results/extensions/](../results/extensions/). FZ0 and descriptive tail severity are not formal ES coverage tests.

Verification: 60 tests passed, original full replay and both core audits passed, 48,144 core risk rows, 768 successful refits, and 90 protected original files unchanged. See [verification](../results/extensions/tail_risk/verification.json), [reproduction guide](../docs/EXTENSION_GUIDE.md) and [implementation hand-back](../docs/IMPLEMENTATION_HAND_BACK.md). Coding-agent assistance contributed implementation and writing; actual personal contributions must be recorded separately.
