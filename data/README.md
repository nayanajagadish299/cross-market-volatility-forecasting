# Private research data

Run `python -m volatility_research.cli prepare` from the repository root. Target interval: 2010-01-01 inclusive to 2026-01-01 exclusive. A modern provider snapshot can revise older observations; archive provenance and hashes privately.

`raw/SPY.csv` and `raw/EEM.csv` retain Close, Adj Close, volume and action fields returned by Yahoo. `raw/provenance.json` records provider, extraction timestamp, package version, adjustment options, adjustment-ratio ranges, corporate-action counts and raw hashes. A failed request writes `status: failed` and the actual error, then raises. No synthetic fallback is allowed.

`processed/prices.csv` contains 4,024 matched explicit Adj Close observations. `processed/returns.csv` contains `100*log(P/P.shift(1))`, dropping only the unavoidable first row. There is no forward filling. Duplicate, unordered, invalid and missing prices are rejected. Calendars must match exactly; investigate a mismatch at the source instead of manufacturing a price. A shared omission is not detectable without an external calendar. `validation.json` records coverage, row counts, observed gaps and SHA-256 hashes. Loading checks these fingerprints and recalculates the returns.

Adjusted prices are provider-defined, total-return-like historical series accounting for dividends and splits, not executable prices or exact after-cost investor returns. The project checks adjustment ratios but does not independently audit every corporate action. Historical data are not point-in-time snapshots.

Files in `raw/` and `processed/` are ignored by Git. Yahoo/yfinance availability does not imply redistribution permission. Keep provider observations private and comply with the applicable terms. Synthetic data appear solely in automated tests and their temporary directories.

## Original-paper input and frozen vintage

`raw/dowjones.txt` comes from the [author DJIA/T-bill file](https://public.econ.duke.edu/~ap172/dowjones.txt). `raw/author_provenance.json` records its source and verified hash. There are 3,131 prices from 23 August 1988 through 22 August 2000, giving 3,130 returns. Repeated prices and zero returns are retained, matching the author sample; no modern exchange-calendar filter is applied. `processed/author_returns.csv` contains percentage-point DJIA returns. The supplied interest-rate column remains in the raw file; the selected replication does not estimate the paper's interest-rate model.

`reference/published_targets.csv` contains transcribed reference values and printed precision. These are comparison values, never substitutes for estimated results. Raw, provenance and processed hashes are recorded in `processed/validation.json`. The frozen specification additionally fingerprints source, settings and references. The prepared private cache is sufficient to rerun this study; missing inputs require network access. Changed vintages require a separate study copy: `download` refuses to refresh an already frozen study. The historical project ZIP is private and excluded from Git.
