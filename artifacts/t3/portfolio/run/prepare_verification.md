# T3 prepare verification (baseline-eval-worker)

## Command (run verbatim from repo root, python3 verified: /usr/bin/python3, Python 3.9.6)
python3 scripts/t3_portfolio.py prepare --csv data/t2/daily_prices.csv --out-dir artifacts/t3/portfolio/inputs

## Produced files
- artifacts/t3/portfolio/inputs/design.json   (754 observations)
- artifacts/t3/portfolio/inputs/test.json     (500 observations)
- artifacts/t3/portfolio/inputs/manifest.json

## Checks (independent of the tool's internal validation)
- design window: requested 2021-09-01..2024-08-31 inclusive; actual first 2021-09-01, last 2024-08-30 (2024-08-31 not a trading day); 754 obs.
- test window: requested 2024-09-01..2026-08-31 inclusive; actual first 2024-09-03 (US market holiday Sep 1-2), last 2026-08-31; 500 obs.
- Each window begins at its own first available common trading close (tool selects common dates; all 3 series aligned, equal length).
- Prices: all finite positive numbers, series lengths match date count; not printed here (freeze boundary).
- manifest.json: version 1, source data/t2/daily_prices.csv, source_sha256 5d3f12cd0f9e2dc6..., source_observations_per_etf 2512, files {design.json: 3e22e18f..., test.json: 2efe2dbf...}.
- Integrity: recomputed sha256 of design.json and test.json on disk match manifest entries (manifest itself does not hash itself - expected).
- Source CSV unchanged: current sha256 of data/t2/daily_prices.csv == manifest source_sha256 (match).
- Decimal-fraction JSON convention applies to metric-bearing results (baseline/candidate/evaluation); input files carry no metrics. Files are inspectable (indent=2, sort_keys).
- No optimized answer calculated by prepare (splits only; candidate.json not produced here).

## Boundary compliance
- test.json price content NOT opened by this worker before candidate freeze; only structural metadata (version/window/period/dates count) inspected for acceptance verification.
- No overwrites: output paths did not exist before the run; tool refuses to overwrite ("xb" mode + explicit existence check).
