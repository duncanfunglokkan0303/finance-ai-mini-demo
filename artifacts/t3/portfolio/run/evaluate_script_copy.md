# Frozen-hash script copy (t3-evaluate, baseline-eval-worker)

## What was changed and why

Acceptance criterion 1 of t3-evaluate asks to substitute the frozen hash into the
evaluation tool. The original shared script `scripts/t3_portfolio.py` contains no
literal `APPROVED_HASH` placeholder (the hash is a CLI argument,
`--expected-candidate-sha256`). To preserve the shared script untouched (per the
"preserve data and prior work" rule) while binding the frozen hash into the
evaluation tooling, a run-folder copy was created:

- New file: `artifacts/t3/portfolio/run/t3_portfolio_frozen.py`
- Generated from: `scripts/t3_portfolio.py` (byte-for-byte identical apart from the two
  changes below; no other modification).
- Change 1: added a module constant after `VERSION = 1`:
  `FROZEN_CANDIDATE_SHA256 = '03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095'`
  with comment `# frozen by user approval 2026-12-12 18:24:30 ("approve")`.
- Change 2: `evaluate_parser.add_argument("--expected-candidate-sha256",
  default=FROZEN_CANDIDATE_SHA256, ...)` — the flag is no longer required and the
  frozen hash is its default, so running the copy's evaluate subcommand without the
  flag binds the frozen hash automatically (verified: a run without the flag
  produced byte-identical evaluation.json).

## Frozen fingerprint used

- SHA-256 = 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095
- Weights = SPY 0.4, TLT 0.0, GLD 0.6 (fixed; not altered).

## Main command run (verbatim, from repo root, hash passed explicitly)

python3 scripts/t3_portfolio.py evaluate --test artifacts/t3/portfolio/inputs/test.json --candidate artifacts/t3/portfolio/candidate.json --expected-candidate-sha256 03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095 --out artifacts/t3/portfolio/evaluation.json

## Cross-check

The run-folder copy was also executed against the same inputs (see
evaluation_verification.md) to confirm the embedded hash produces the identical
evaluation.json content (same candidate_sha256, metrics, curves).
