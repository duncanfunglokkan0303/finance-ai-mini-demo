# T3 Page Build Note (optimizer-page-worker)

Date: 2026-12-12 (web session, Asia/Shanghai)
Status: COMPLETED — page built, sanity-checked, reader requirements verified.

## 1. Exact command run (from repo root, after freeze + evaluate)
```bash
python3 scripts/t3_portfolio.py page \
  --baseline artifacts/t3/portfolio/baseline-design.json \
  --candidate artifacts/t3/portfolio/candidate.json \
  --evaluation artifacts/t3/portfolio/evaluation.json \
  --out docs/t3/portfolio/index.html
```
- Output: `docs/t3/portfolio/index.html` (created by the tool; docs/ did not exist before).
- The tool verified internally: base/candidate/evaluation design_sha256 agreement and
  evaluation.candidate_sha256 == frozen candidate.json bytes (hash-bound handoff).

## 2. Post-processing (starter -> completed page)
The tool's starter page leaves a placeholder "Team interpretation" section and labels metric
columns only "Design"/"Test". To meet the task and the reader's personal requirement, the page
was completed with `artifacts/t3/portfolio/run/page_build.py` (Python 3 stdlib, offline),
which:
- Re-read the three JSON artifacts and re-verified the same handoff hashes + weights match.
- Moved a summary group (frozen weights, test comparison, conclusion) to the top.
- Period-labelled EVERY performance number: each metric row is headed
  "Design (2021-09-01 to 2024-08-31)" or "Test (2024-09-01 to 2026-08-31)"; charts and
  section titles also carry the exact test window dates.
- Rendered frozen weights exactly as "SPY 0.4 / TLT 0.0 / GLD 0.6" (and equal-weight baseline
  as SPY 0.333333 / TLT 0.333333 / GLD 0.333333), matching candidate.json and the report.
- Added period objects with actual closes: design 2021-09-01 to 2024-08-30 (754 observations),
  test 2024-09-03 to 2026-08-31 (500 observations).
- Wrote the Team interpretation from actual results (design/test candidate-vs-baseline
  comparison, whether the design advantage persisted, and a condition/limitation that could
  change the conclusion: 60% GLD / no TLT exposure and reliance on GLD appreciation in the
  test window, plus the retrospective-holdout, no-costs limitations).
- Kept the page fully self-contained: inline SVG charts, no external libraries/API/keys.

Note on overwrites: index.html was first created by the official page command (required step)
and then replaced by page_build.py as the same page task's completion step; baseline-design.json,
candidate.json and evaluation.json were only read, never modified. No other outputs overwritten.

## 3. Sanity checks (all passed)
- HTML well-formed: stdlib HTMLParser reports no unmatched/unclosed tags.
- Values consistent with JSON: all 4 unique metric rows (summary + detailed tables) match
  baseline-design.json / candidate.json / evaluation.json at 2-decimal display rounding:
  - Design baseline 12.43% / -22.81%; Design candidate 33.94% / -17.81%
  - Test baseline 37.13% / -11.64%; Test candidate 63.30% / -17.01%
- Reader personal requirement verified on the rendered HTML:
  - every performance number labelled with exact window dates (Design 2021-09-01 to 2024-08-31 /
    Test 2024-09-01 to 2026-08-31) -> True
  - frozen weights on page exactly "SPY 0.4 / TLT 0.0 / GLD 0.6" -> True
  - summary group near top; full charts/method below -> True
  - nav and drawdown charts present (test period) -> True
  - condition/limitation that could change the conclusion -> True
  - source SHA-256 and frozen candidate SHA-256 shown -> True
  - self-contained (no <script>, <link>, http(s) references) -> True

## 4. Files
- Page: docs/t3/portfolio/index.html
- Build script: artifacts/t3/portfolio/run/page_build.py
- Plan (pre-freeze): artifacts/t3/portfolio/run/page-build-plan.md

## 5. Next step
- Report to Leader with page path, exact command, and reader-requirement compliance;
  hand off to #t3-review (reviewer opens the page in a browser).
