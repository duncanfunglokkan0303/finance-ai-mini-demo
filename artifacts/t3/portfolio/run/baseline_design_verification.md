# T3 baseline-design verification (baseline-eval-worker)

## Command (run verbatim from repo root)
python3 scripts/t3_portfolio.py baseline --design artifacts/t3/portfolio/inputs/design.json --out artifacts/t3/portfolio/baseline-design.json

## Output file
- artifacts/t3/portfolio/baseline-design.json

## Verified facts
- kind = baseline-design, version = 1
- weights: exact equal thirds SPY/TLT/GLD = 0.3333333333333333 each (JSON decimal fractions; sum to 1 within 1e-12)
- design period: requested 2021-09-01..2024-08-31; actual 2021-09-01..2024-08-30; 754 observations
- metrics (decimal fractions): total_return = 0.1242581855813576 (12.43%); max_drawdown = -0.22812971277165162 (-22.81%), nonpositive
- curve: 754 rows {date, nav, drawdown}; first = 2021-09-01 nav 100.0 dd 0.0; last = 2024-08-30 nav 112.4258 dd -0.0054
- design_sha256 (3e22e18f681111e5...) matches manifest entry for inputs/design.json; source_sha256 matches manifest source

## Independent recomputation (from inputs/design.json only, same formulas)
- nav = 100 * sum(w_i * P_i,t / P_i,first); total return = nav[-1]/100 - 1; dd = nav/running_peak - 1; max = min(dd)
- Recompute: total_return 0.1242581855813576, max_drawdown -0.22812971277165162 -> exact match with tool output (diff < 1e-15)

## Boundary compliance
- Read only inputs/design.json; did not open test.json or the full CSV.
- No overwrites: artifacts/t3/portfolio/baseline-design.json did not exist before the run; tool refuses overwrite.
- Full precision kept; rounding only for display above.
