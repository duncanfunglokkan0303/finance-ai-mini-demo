# T3 evaluation verification (baseline-eval-worker)

## Frozen fingerprint (user approval 2026-12-12 18:24:30, verbatim "approve")
- SHA-256 = 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095
- Weights = SPY 0.4, TLT 0.0, GLD 0.6 (fixed; not altered)

## Main command (verbatim, from repo root)
python3 scripts/t3_portfolio.py evaluate --test artifacts/t3/portfolio/inputs/test.json --candidate artifacts/t3/portfolio/candidate.json --expected-candidate-sha256 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095 --out artifacts/t3/portfolio/evaluation.json

## Pre-run integrity checks
- candidate.json on disk sha256 == frozen hash (match). Weights in candidate.json = SPY 0.4 / TLT 0.0 / GLD 0.6.
- evaluation.json did not exist before the run (no overwrite).

## evaluation.json content (verified)
- version 1, kind evaluation
- period: requested 2024-09-01..2026-08-31; actual first 2024-09-03, last 2026-08-31; observations 500
- candidate_sha256 = 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095 (== frozen)
- design_sha256 3e22e18f... (matches inputs/design.json manifest entry)
- test_sha256 2efe2dbf... (matches inputs/test.json manifest entry)
- source_sha256 5d3f12cd... (matches manifest source)
- candidate weights SPY 0.4 / TLT 0.0 / GLD 0.6 (sum to 1 within 1e-12)
- candidate test metrics (decimal fractions): total_return = 0.633011172262822; max_drawdown = -0.17009185587657483 (nonpositive)
- candidate curve: 500 rows {date, nav, drawdown}; first 2024-09-03 nav 100.0 dd 0.0; last 2026-08-31 nav 163.3011 dd -0.0948
- baseline test metrics (equal thirds): total_return = 0.37129330459997156; max_drawdown = -0.11644529851383778

## Independent recomputation (own stdlib calculation, reproduction commands)
From artifacts/t3/portfolio/inputs/test.json + frozen weights, same fixed formulas:
  nav[t] = 100 * sum(w_i * P_i,t / P_i,first); total_return = nav[-1]/100 - 1;
  dd[t] = nav[t]/running_peak - 1; max_drawdown = min(dd), nonpositive.
  (script equivalent):
  python3 - <<'EOF'
  import json, math
  test = json.load(open("artifacts/t3/portfolio/inputs/test.json"))
  w = {"SPY": 0.4, "TLT": 0.0, "GLD": 0.6}
  prices = test["prices"]
  nav = [100*math.fsum(w[t]*(prices[t][i]/prices[t][0]) for t in ("SPY","TLT","GLD")) for i in range(len(test["dates"]))]
  nav[0]=100.0; peak=nav[0]; min_dd=0.0
  for v in nav: peak=max(peak,v); min_dd=min(min_dd, v/peak-1)
  print(nav[-1]/100-1, min_dd)
  EOF
- Result: total_return 0.633011172262822, max_drawdown -0.17009185587657483
  -> exact match with evaluation.json candidate metrics (diff < 1e-15).
- Baseline recomputation (equal thirds on test): 0.37129330459997156 / -0.11644529851383778
  -> exact match with evaluation.json baseline metrics.

## Cross-check: frozen-hash script copy
- Run-folder copy artifacts/t3/portfolio/run/t3_portfolio_frozen.py embeds the frozen hash
  (FROZEN_CANDIDATE_SHA256 constant; --expected-candidate-sha256 defaults to it). See
  evaluate_script_copy.md for what was changed. The original scripts/t3_portfolio.py is unmodified.
- Ran the copy WITHOUT the hash flag:
  python3 artifacts/t3/portfolio/run/t3_portfolio_frozen.py evaluate --test artifacts/t3/portfolio/inputs/test.json --candidate artifacts/t3/portfolio/candidate.json --out artifacts/t3/portfolio/run/evaluation_frozen_copy_check.json
- Output byte-identical to evaluation.json (sha256 both 802d5bab5a079b92def9276495658f87500210e9f89f4f1c183635477aba19e7).

## evaluation.json file sha256
802d5bab5a079b92def9276495658f87500210e9f89f4f1c183635477aba19e7

## Boundary compliance
- Candidate frozen before any test-price opening; test prices read only after hash-bound
  evaluate passed (tool refuses to open test input on hash mismatch).
- No overwrites, no installs, no commits/pushes/publishing. Full precision kept.
