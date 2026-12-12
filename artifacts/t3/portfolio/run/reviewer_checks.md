# Independent Reviewer — Detailed Check Results (T3)

Reviewer: reviewer (Independent Reviewer)
Date: 2026-12-12 (design freeze passed; evaluation.json present)
Scope: independent re-derivation from committed artifacts, stdlib only, offline.
Script: `run/reviewer_independent_check.py` (from-scratch implementation, does NOT
import or invoke `scripts/t3_portfolio.py` — every number below is re-derived).

Reproduction command (from repository root):

```bash
python3 artifacts/t3/portfolio/run/reviewer_independent_check.py
```

---

## 1. All four return/drawdown pairs (independent implementation)

Backtest math: nav[t] = 100 × Σ w[i] × P[i,t]/P[i,first]; nav[0] := 100;
total_return = nav[-1]/100 − 1; max_drawdown = min(value/peak − 1).

| Window | Portfolio | Total return | Max drawdown | Period (first..last, closes) |
|---|---|---|---|---|
| Design | Equal-weight baseline (SPY .3333/TLT .3333/GLD .3333) | +0.124258185581 | −0.228129712772 | 2021-09-01 .. 2024-08-30 (754) |
| Design | Frozen candidate (SPY 0.4/TLT 0.0/GLD 0.6) | +0.339369495164 | −0.178135549858 | 2021-09-01 .. 2024-08-30 (754) |
| Test | Equal-weight baseline | +0.371293304600 | −0.116445298514 | 2024-09-03 .. 2026-08-31 (500) |
| Test | Frozen candidate | +0.633011172263 | −0.170091855877 | 2024-09-03 .. 2026-08-31 (500) |

Cross-checks against committed artifacts (all within 1e-12):

- baseline-design.json metrics match design baseline. ✓
- candidate.json metrics match design candidate. ✓
- evaluation.json baseline metrics match independent test baseline. ✓
- evaluation.json candidate metrics match independent test candidate. ✓
- baseline-design.json curve nav matches at all 754 points. ✓
- candidate.json curve nav matches at all 754 points. ✓
- evaluation.json baseline test curve nav matches at all 500 points. ✓
- evaluation.json candidate test curve nav matches at all 500 points. ✓

Note: the design window last close is 2024-08-30 and the test window first close
is 2024-09-03 (2024-09-01 is a Sunday; 2024-09-02 US Labor Day holiday) — each
window starts at its own first available common trading close, per the fixed rule.

Interpretation of the four pairs (observed, not normative):
- Candidate improved design max-drawdown loss (0.1781 vs baseline 0.2281) with higher
  design return (0.3394 vs 0.1243).
- In the test window the candidate's drawdown loss is WORSE than the baseline's
  (0.1701 vs 0.1164), though its test return is higher (0.6330 vs 0.3713).
  The design-period drawdown advantage did NOT persist in the test window.
- Design and test windows have different lengths (754 vs 500 closes); per the fixed
  rules their total returns are not directly comparable growth rates.

---

## 2. Full 67-candidate design selection check

Enumeration: 66 long-only 10%-grid triples (SPY a/10, TLT b/10, GLD (10−a−b)/10
for a in 0..10, b in 0..10−a) + exact equal thirds = 67 candidates.

Rule re-implementation (mirrors the fixed rules exactly):
1. Eligibility: design total return ≥ baseline total return − 1e-12.
2. Minimum loss = min(−max_drawdown) over eligible (nonnegative loss, incl. zero).
3. Ties: candidates with −max_drawdown ≤ min_loss + 1e-12.
4. Tie-break: if baseline among ties → baseline; else highest return (within 1e-12),
   then ascending (SPY, TLT, GLD) weights.
5. No-improvement fallback: retain baseline unless selected max_drawdown > baseline
   max_drawdown + 1e-12 (i.e. loss strictly smaller by more than 1e-12).

Results:
- Baseline design: return +0.124258185581, maxdd −0.228129712772.
- Candidates enumerated: 67. Eligible: 39.
- Minimum nonnegative loss among eligible: 0.178135549858 (candidate SPY 0.4/TLT 0.0/GLD 0.6).
- Ties within 1e-12 of minimum loss: exactly 1 (the same candidate); baseline is NOT
  among the drawdown ties, so the higher-return/ascending-weights tie-break was not
  needed (single tie).
- Selected pre-fallback: SPY 0.4 / TLT 0.0 / GLD 0.6, return +0.339369495164,
  maxdd −0.178135549858.
- Improvement: loss 0.1781 < baseline 0.2281 − 1e-12 → strictly improved → keep
  candidate (fallback not triggered). `improved_design_drawdown = true`.
- FINAL: SPY 0.4 / TLT 0.0 / GLD 0.6.

Verification against candidate.json:
- Final weights equal candidate.json weights (SPY 0.4, TLT 0.0, GLD 0.6). ✓
- eligible_count 39 == candidate.json eligible_count 39. ✓
- Selection metrics equal candidate.json metrics. ✓

---

## 3. Freeze / evaluation handoff check

- Approved frozen candidate SHA-256 (from task brief / Leader record):
  `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`
- On-disk candidate.json SHA-256 (bytes of the file as committed):
  `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095` ✓ matches.
- evaluation.json `candidate_sha256`: `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`
  — equals the on-disk hash and the approved hash. ✓
- evaluation.json candidate weights == candidate.json weights (SPY 0.4, TLT 0.0, GLD 0.6). ✓
  → evaluation used ONLY the frozen candidate.
- Input handoff: manifest design.json SHA-256 `3e22e18f…`; baseline-design.json and
  candidate.json both record `design_sha256 == manifest design.json`. ✓
- manifest test.json SHA-256 `2efe2dbf…`; evaluation.json `test_sha256 == manifest test.json`. ✓
- Source SHA-256 `5d3f12cd…` is consistent across manifest, design inputs, baseline,
  candidate and evaluation. ✓

---

## 4. Hash register (full values)

| File | SHA-256 |
|---|---|
| inputs/design.json | 3e22e18f681111e545c86f852507506bb3ab4b10659aff480f5100e78b694763 |
| inputs/test.json | 2efe2dbf502737800eda00f2dcc60c0cc82e982c216a8bdb1737a799bfa5ddb1 |
| candidate.json (on disk) | 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095 |
| evaluation.json candidate_sha256 | 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095 |
| source data/t2/daily_prices.csv | 5d3f12cd0f9e2dc6cdefaf4fd42bf58189076426eaf782cd741d51130aea711f |

---

## 5. Status

All independent checks passed (exit code 0): four pairs match, 67-candidate
selection is the correct selection, handoff hashes match end-to-end.
Page render check and t3-notes.md summary follow in separate steps.
