# T3 Notes — Portfolio Research Experiment

## Agent check summary (Independent Reviewer)

*Author: reviewer (Independent Reviewer). Date: 2026-12-12. This section stands on its own; the Leader appends "My three decisions" below after final acceptance, preserving this section.*

### Approved candidate version and freeze/evaluation sequence

- Frozen candidate file: `artifacts/t3/portfolio/candidate.json`, weights `SPY 0.4 / TLT 0.0 / GLD 0.6`.
- Approved (frozen) SHA-256 of the candidate file: `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`.
- On-disk `candidate.json` SHA-256 verified by the reviewer: `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095` — **matches the approved hash**.
- Freeze/evaluation sequence followed by the team: plan approved → `prepare` split inputs → design-only `baseline` + `optimize` (parallel) → candidate frozen by the student in chat (hash bound to the file version) → hash-bound `evaluate` on the test window → static `page` built → reviewer checks.
- `evaluation.json` records `candidate_sha256 = 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`, equal to the on-disk hash and the approved hash; its candidate weights equal the frozen candidate's weights. **Evaluation used only the frozen candidate.**
- Input handoff hashes verified end-to-end: `inputs/design.json` = `3e22e18f681111e545c86f852507506bb3ab4b10659aff480f5100e78b694763`, `inputs/test.json` = `2efe2dbf502737800eda00f2dcc60c0cc82e982c216a8bdb1737a799bfa5ddb1`, source `data/t2/daily_prices.csv` = `5d3f12cd0f9e2dc6cdefaf4fd42bf58189076426eaf782cd741d51130aea711f`; `baseline-design.json` and `candidate.json` both record `design_sha256` equal to the manifest's design.json hash.

### Actual checks performed (independent method)

All review code, detailed results and reproduction commands are in `artifacts/t3/portfolio/run/` (`reviewer_independent_check.py`, `reviewer_checks.md`, `render/`). The reviewer's script is a from-scratch stdlib implementation — it does **not** import or re-run `scripts/t3_portfolio.py`, so a shared bug in the starter tool would surface as a disagreement.

1. **All four return/drawdown pairs** independently recomputed from the committed JSON inputs (`design.json`, `test.json`, `baseline-design.json`, `candidate.json`, `evaluation.json`): nav = 100 × Σ w·P[t]/P[first], nav[0] := 100, total return = last/100 − 1, max drawdown = min(value/peak − 1), tolerance 1e-12. Results:

   | Window | Portfolio | Total return | Max drawdown | Closes |
   |---|---|---|---|---|
   | Design | Equal-weight baseline | +0.124258185581 | −0.228129712772 | 754 |
   | Design | Frozen candidate (SPY .4/TLT 0/GLD .6) | +0.339369495164 | −0.178135549858 | 754 |
   | Test | Equal-weight baseline | +0.371293304600 | −0.116445298514 | 500 |
   | Test | Frozen candidate | +0.633011172263 | −0.170091855877 | 500 |

   All four pairs match the committed artifacts within 1e-12, including every nav point of both design curves (754 each) and both test curves (500 each).

2. **Full 67-candidate design selection check** independently enumerated (66 long-only 10%-grid triples + exact equal thirds). Eligibility: design return ≥ baseline return − 1e-12 → **39 eligible**. Objective: minimize nonnegative max-drawdown loss; minimum loss = 0.178135549858. Drawdown ties within 1e-12: exactly **1** (the selected candidate); baseline not among the ties, so the higher-return / ascending-SPY/TLT/GLD tie-breaks did not need to be applied. Selected: SPY 0.4 / TLT 0.0 / GLD 0.6, design return +0.339369495164, maxdd −0.178135549858. No-improvement fallback not triggered (loss 0.1781 < baseline 0.2281 by ≫ 1e-12). **Selection matches `candidate.json` exactly** (weights, metrics, `eligible_count = 39`, `improved_design_drawdown = true`).

3. **Freeze/evaluation handoff** checked (hashes above): on-disk candidate hash == approved hash == `evaluation.json` `candidate_sha256`; evaluation candidate weights == frozen weights.

4. **Page render check in a real browser**: `docs/t3/portfolio/index.html` opened in headless Google Chrome (Blink). Verified the rendered page (not only source): summary weights **SPY 0.4 / TLT 0 / GLD 0.6** (and equal-weight baseline 0.333333 each) match the frozen weights exactly; the design/test comparison table shows all four pairs with **period labels on every performance number** (Design 2021-09-01 to 2024-08-31 / Test 2024-09-01 to 2026-08-31), rounded only for display (12.43%/−22.81%, 33.94%/−17.81%, 37.13%/−11.64%, 63.30%/−17.01%); both SVG charts (test portfolio value, test drawdown) render as graphics with dashed baseline / solid candidate series, axis labels and legend; Conclusion, Team interpretation, Method/source/limits, the retrospective-holdout caveat and the required condition/limitation are present; the full page renders completely (no cut-off sections); both SHA-256 values are displayed. Rendered screenshots and the rendered DOM are in `run/render/`. (Note: the Playwright browser sandbox blocked `file://`/localhost, so the render check was performed with the locally installed headless Chrome instead — a genuine browser render.)

### Key findings

- Design window: the candidate improved the equal-weight baseline on both metrics (return 33.94% vs 12.43%; drawdown −17.81% vs −22.81%).
- Test window: the candidate's return advantage persisted and widened (63.30% vs 37.13%), **but its drawdown advantage did not persist** — the candidate drew down more than the baseline (−17.01% vs −11.64%). The candidate's overall record is a return/drawdown trade-off in the test window.
- All four pairs, the 67-candidate selection and the handoff were verified independently and agree with the artifacts; the page renders correctly with the frozen weights.

### Unresolved issues / limitations

- The design-period drawdown advantage did **not** carry into the test window; whether the candidate "improves the trade-off" therefore depends on the weighting of return vs drawdown in a later period. No claim that historical results identify a strategy that always makes money.
- This is a retrospective holdout on a single historical split of three assets; the recorded hash proves which file was evaluated but cannot by itself prove when test data was first seen. Any future tuning after viewing test results would need a separate exploratory label.
- Test-window totals are not directly comparable to design-window totals as growth rates (different window lengths, 500 vs 754 closes; each window starts at its own first available common close).
- No trading costs, fees, slippage or taxes are modeled; the candidate concentrates 60% in GLD, so a sustained gold decline or a correlation-regime shift could reverse the test-period ranking (this is the page's stated condition/limitation).

## My three decisions

*Recorded by the Leader from the student's exact words in chat (2026-12-12, web), after the Reviewer's Agent check summary; the review section above is preserved unchanged.*

1. **Plan approval** — "Approve plan". The proposed execution plan (gate order, owners, dependencies, boundaries) was approved before any work started.

2. **Candidate freeze (with dependency comparison)** — "approve". The candidate SPY 0.4 / TLT 0.0 / GLD 0.6 (SHA-256 `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`) was frozen in chat and bound to the file fingerprint; its weights were kept fixed. Waiting prediction — "t3-evaluate waits for your candidate-freeze approval, because the tool checks the approved SHA-256 before opening test data and the chat record is the approval" — the student confirmed "Yes, that is my prediction"; verified against the task board: t3-evaluate was created only after the freeze message.

3. **Acceptance** — "Accept". The deliverables (`docs/t3/portfolio/index.html` and `artifacts/t3/portfolio/t3-notes.md`) were accepted as final, including the Reviewer's independent checks and the disclosed limitations.
