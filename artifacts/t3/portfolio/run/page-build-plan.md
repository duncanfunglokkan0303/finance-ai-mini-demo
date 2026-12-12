# T3 Page Build Plan (optimizer-page-worker)

Status: PREPARED — task #t3-page blocked by #t3-evaluate (awaiting freeze gate + evaluation.json).

## 1. Exact command (run from repo root after #t3-evaluate completes)
```bash
python3 scripts/t3_portfolio.py page \
  --baseline artifacts/t3/portfolio/baseline-design.json \
  --candidate artifacts/t3/portfolio/candidate.json \
  --evaluation artifacts/t3/portfolio/evaluation.json \
  --out docs/t3/portfolio/index.html
```
- Output path currently absent (`docs/` does not exist) → no overwrite risk; `page` command refuses overwrites anyway.
- Command validates handoff hashes internally: base/candidate/result design_sha256 must agree, and
  result.candidate_sha256 must equal the frozen candidate.json bytes. Do NOT alter candidate.json/evaluation.json.

## 2. Starter page behaviour (from scripts/t3_portfolio.py page(), read-only inspection)
- Generates sections: Frozen initial allocation; Return and drawdown table (Window × Portfolio × Total return × Max drawdown); Test-period nav chart (inline SVG, no external libs); Test-period drawdown chart; a placeholder `<section class="pending">Team interpretation</section>`; Method/source/limits.
- Weight line uses percent formatting: `SPY 40.00% / TLT 0.00% / GLD 60.00%`.
- Metric table columns are labelled only "Design"/"Test" without the exact window dates in every cell.

## 3. Post-processing required to meet acceptance criteria (esp. reader personal requirement)
1. Replace the placeholder Team interpretation with real interpretation from actual results (compare candidate vs baseline within each window; state whether the design advantage persisted in the test period; name a condition/limitation that could change the conclusion).
2. Period-label EVERY performance number: each metric cell must carry its window label with exact dates,
   e.g. "Design (2021-09-01 to 2024-08-31)" and "Test (2024-09-01 to 2026-08-31)".
   Note: evaluation.json period object carries actual first/last trading dates + observation count; use those,
   with requested dates also shown if they differ.
3. Frozen weights on page must match report exactly: show SPY 0.4 / TLT 0.0 / GLD 0.6 (decimal fractions)
   alongside percent form for readability. Verify against candidate.json weights.
4. Keep summary group (weights, test comparison, conclusion) near the top; charts/method below.
5. Page remains self-contained: inline SVG only, no external libraries/API/keys.

## 4. Sanity checks (before reporting)
- HTML well-formed (parse with Python stdlib html.parser or manual check of structure).
- Every number on the page cross-checked against evaluation.json / baseline-design.json / candidate.json.
- Confirm page shows exactly the frozen weights and both design/test metrics for baseline & candidate.
- Record final page-build note (this file → append or new dated note) after successful build.

## 5. Report
- Page path (docs/t3/portfolio/index.html), exact command run, and how each reader requirement was met.
