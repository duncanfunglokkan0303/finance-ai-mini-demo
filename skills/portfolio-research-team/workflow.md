# Workflow: Fixed-rule ETF portfolio research with human approval gates, hash-bound evaluation, and independent review

## Overview

```mermaid
graph TD
  A[Leader: Pre-flight + plan approval gate] --> B[Baseline & Eval Worker: prepare inputs]
  B --> C[Baseline & Eval Worker: baseline-design.json]
  B --> D[Optimizer & Page Worker: candidate.json design-only]
  C --> F{Gate: candidate freeze<br/>human approves + SHA-256 bound}
  D --> F
  F -- approved --> E[Baseline & Eval Worker: hash-bound evaluate]
  E --> G[Optimizer & Page Worker: static page]
  G --> H[Independent Reviewer: 4 checks + check summary]
  H --> I{Gate: final acceptance<br/>human accepts or requests revision}
  I -- accept --> J[Final report + t3-notes.md decisions]
  I -- revise --> H
```

Pattern: **C+A mixed** — a specialization pipeline (C: hard sequential handoffs with quality gates) with an adversarial independent Reviewer (A) at the final gate. Single-agent failure mode being solved: stage-boundary blurring and convergent self-review — the person who selects a candidate cannot be the same one who evaluates it or the same one who verifies the selection.

## Detailed Steps

### Step 0 — Pre-flight: dependency and data check

- **Executor**: Leader
- **Input**: [dependencies.yaml](dependencies.yaml), repo paths
- **Action**: verify `python3` (stdlib-only, offline), `scripts/t3_portfolio.py` (subcommands prepare/baseline/optimize/evaluate/page), a browser for the page render check, and the fixed data inputs (`data/t2/daily_prices.csv`, `data/t2/data_dictionary.md`, `data/t2/fund_info.csv`). Confirm no prior T3 outputs exist at the target paths or that preservation is in place.
- **Output**: pre-flight report to the human; missing `required: true` items block start.
- **Quality gate**: human decides go/no-go (Agent does NOT auto-decide).

### Step 1 — Plan approval gate (approval #1)

- **Executor**: Leader ↔ human
- **Input**: team plan (gate order, owners, dependencies, boundaries)
- **Action**: Leader presents the plan; human explicitly approves in chat (verbatim words recorded).
- **Output**: `{run_folder}/gate-ledger.json` written with `gates.plan_approval = {status: approved, timestamp, unresolved_issues}`; plan-approval decision reserved for the final note.
- **Quality gate**: no prepare step starts until the ledger shows `plan_approval.status == approved`. If the human does not approve, the run stops (pending gate — never inferred).

### Step 2 — Prepare inputs (serial)

- **Executor**: Baseline & Evaluation Worker
- **Input**: `{repo_root}/data/t2/daily_prices.csv` (unchanged; read `data/t2/data_dictionary.md` for provenance and validation limits)
- **Action**: run `python3 scripts/t3_portfolio.py prepare --csv {repo_root}/data/t2/daily_prices.csv --out-dir {repo_root}/artifacts/t3/portfolio/inputs`. Validates the source; does NOT calculate an optimized answer.
- **Output**: `inputs/design.json`, `inputs/test.json`, `inputs/manifest.json` (period objects with requested/actual first/last dates and observation counts; hashes connecting handoffs).
- **Serial / Parallel**: serial, before the design phase.
- **Quality gate**: manifest exists with correct design window (2021-09-01..2024-08-31) and test window (2024-09-01..2026-08-31) period objects; fail → do not proceed to design; re-run prepare after fixing input, never by hand-editing JSON.

### Step 3 — Design-only baseline ∥ optimize (parallel)

- **Executor**: Baseline & Evaluation Worker (baseline) ∥ Optimizer & Page Worker (optimize)
- **Input**: both read `inputs/design.json` only (no test.json, no full CSV)
- **Action**: run in parallel:
  - `python3 scripts/t3_portfolio.py baseline --design {repo_root}/artifacts/t3/portfolio/inputs/design.json --out {repo_root}/artifacts/t3/portfolio/baseline-design.json`
  - `python3 scripts/t3_portfolio.py optimize --design {repo_root}/artifacts/t3/portfolio/inputs/design.json --out {repo_root}/artifacts/t3/portfolio/candidate.json`
  - The optimizer computes its own equal-weight baseline for selection (does not depend on the baseline file).
- **Output**: `baseline-design.json` (equal-thirds, design metrics, curves); `candidate.json` with printed SHA-256, weights, design metrics, selection evidence.
- **Serial / Parallel**: parallel (independent; do not wait on each other).
- **Quality gate**: both files exist and pass schema (period object, decimal-fraction metrics, curve rows); `optimize` printed a candidate SHA-256; fail → re-run the failing subcommand only. STOP here — no evaluation yet.

### Step 4 — Candidate freeze gate (approval #2, hash-bound)

- **Executor**: Leader ↔ human
- **Input**: `candidate.json` (weights, rules, design evidence, printed SHA-256)
- **Action**: Leader presents candidate weights/rules/design evidence and the exact printed hash; the human explicitly approves the identified candidate in chat (need not copy the hash); Leader binds the approval to the recorded file version (the printed SHA-256 of the on-disk file) and relays it to the evaluation task owner. Preserve the file.
- **Output**: `{run_folder}/gate-ledger.json` updated with `gates.candidate_freeze = {status: approved, timestamp, frozen_sha256: <exact hash>, approved_weights: {...}}`; the approved hash becomes the `APPROVED_HASH` used by evaluate.
- **Quality gate**: freeze is pending until the human explicitly approves — never inferred from silence or plan approval. If the human rejects, the candidate search may be revisited only as a NEW design-only cycle (no test data involved).

### Step 5 — Hash-bound evaluate on test (serial, post-freeze)

- **Executor**: Baseline & Evaluation Worker
- **Input**: `inputs/test.json`, `candidate.json`, `APPROVED_HASH` (from the ledger's `frozen_sha256`), `{run_folder}/gate-ledger.json`
- **Action**:
  1. **Evaluation pre-flight (mandatory)**: compute the on-disk `candidate.json` SHA-256 and compare against the gate ledger's `frozen_sha256`. **Refuse to run evaluate unless they are equal** — this check catches a changed file; the chat record establishes the human approval.
  2. If equal, run `python3 scripts/t3_portfolio.py evaluate --test {repo_root}/artifacts/t3/portfolio/inputs/test.json --candidate {repo_root}/artifacts/t3/portfolio/candidate.json --expected-candidate-sha256 <APPROVED_HASH> --out {repo_root}/artifacts/t3/portfolio/evaluation.json`.
- **Output**: `evaluation.json` including the SHA-256 of the frozen candidate bytes, test-period object, metrics, curves.
- **Serial / Parallel**: serial; runs only after the freeze gate.
- **Quality gate**: `evaluation.json` exists, `candidate_sha256 == frozen_sha256` (ledger), weights match the frozen weights; mismatch → do not proceed, surface to Leader/human (hash changed ⇒ new freeze required, never silent override).

### Step 6 — Integrate static page (serial)

- **Executor**: Optimizer & Page Worker
- **Input**: `baseline-design.json`, `candidate.json`, `evaluation.json`
- **Action**: run `python3 scripts/t3_portfolio.py page --baseline {repo_root}/artifacts/t3/portfolio/baseline-design.json --candidate {repo_root}/artifacts/t3/portfolio/candidate.json --evaluation {repo_root}/artifacts/t3/portfolio/evaluation.json --out {repo_root}/docs/t3/portfolio/index.html`; then complete the "Team interpretation" from actual results and put weights, test comparison, and conclusion near the top for a readable screenshot. Preserve source numbers, the frozen candidate and the method; the page stays self-contained (no external libraries, API calls or keys).
- **Output**: `docs/t3/portfolio/index.html` — weights, design/test metric comparison, test portfolio-value and drawdown curves, interpretation, sources, limitations, and the required condition/limitation that could change the conclusion.
- **Serial / Parallel**: serial; after evaluation.
- **Quality gate**: page contains top summary (weights + test comparison + conclusion), full charts/method below, period labels on every performance number, frozen weights exactly matching `candidate.json`; fail → targeted correction by the page author, then recheck.

### Step 7 — Independent review (serial, adversarial)

- **Executor**: Independent Reviewer
- **Input**: all committed JSON inputs (`design.json`, `test.json`, `baseline-design.json`, `candidate.json`, `evaluation.json`), `APPROVED_SHA256` + gate ledger, rendered page, `{run_folder}`
- **Action**: build own from-scratch stdlib review code in the run folder (repeating the same starter command alone is insufficient evidence); recompute all four return/drawdown pairs (baseline & candidate × design & test); independently enumerate all 67 design candidates with return eligibility, selection, tie-breaking and fallback; check the freeze/evaluation handoff (on-disk hash == approved hash == evaluation `candidate_sha256`); open the page in a browser to verify the rendered result. Must not open test prices or compute test results before the freeze; does not author candidate/evaluation/page.
- **Output**: review code + detailed results + reproduction commands in `{run_folder}`; Agent check summary in `t3-notes.md` (stand-alone: actual checks, independent method, key findings, approved candidate version, freeze/evaluation sequence, unresolved issues).
- **Serial / Parallel**: serial; after page.
- **Quality gate**: all four pairs match at 1e-12, 67-candidate selection matches `candidate.json`, handoff hashes equal, page renders in a browser; any disagreement is recorded explicitly and kicked back to the responsible author for a targeted correction, then rechecked (see bind.md § Failure Handling).

### Step 8 — Final acceptance gate (approval #3) + note completion

- **Executor**: Leader ↔ human; Reviewer summary preserved
- **Input**: Reviewer's Agent check summary, rendered page
- **Action**: Leader appends **My three decisions** to `t3-notes.md` using the human's exact words from chat (plan approval, dependency comparison + candidate freeze, acceptance or remaining concern — 1–2 sentences each), preserving the review section and avoiding concurrent edits. Human explicitly accepts or requests a targeted revision.
- **Output**: `{run_folder}/gate-ledger.json` updated with `gates.final_acceptance = {status: approved, timestamp, unresolved_issues}`; final `t3-notes.md`.
- **Quality gate**: acceptance is explicit, not inferred; if revision requested, the responsible author makes a targeted correction and the Reviewer rechecks the affected result before updating the summary; ledger reflects the final status.

### Step 9 — Final: emit completion report

- **Executor**: Leader
- **Input**: all artifacts, gate ledger, Reviewer summary, human decisions
- **Action**: integrate by enforcing the gates (C-pattern) and surfacing any Reviewer disagreement verbatim (A-pattern — Leader never mediates; resolution is the human's call).
- **Output**: completion report in the format below.

#### Final Report Format

```markdown
# Portfolio Research Completion Report

## Summary
<1-3 sentences: what was run, which candidate was frozen, whether the design advantage persisted>

## Gate ledger (machine-readable)
- plan_approval: {status, timestamp, unresolved_issues}
- candidate_freeze: {status, timestamp, frozen_sha256, approved_weights}
- final_acceptance: {status, timestamp, unresolved_issues}

## Required outputs
- Page: docs/t3/portfolio/index.html (rendered, self-contained, period-labelled)
- Note: artifacts/t3/portfolio/t3-notes.md (Agent check summary + three decisions verbatim)
- Evidence: artifacts/t3/portfolio/run/ (review code, results, reproduction commands, gate-ledger.json)

## Boundary compliance
- Test prices opened before freeze: no | stdlib only + offline: yes | installs/commits/pushes/publishing: none
- Overwrites: none | revision dirs used: {none | paths}

## Contradictions / unresolved issues (A-pattern — surfaced verbatim, NOT mediated)
- {Reviewer finding vs artifact claim, if any — human decides}

## Human decisions (verbatim)
- Plan approval: "..."
- Candidate freeze: "..."
- Acceptance: "..."
```

## Fixed experiment rules (referenced by Steps 2–7)

1. **Input**: the existing `data/t2/daily_prices.csv`, unchanged; read `data/t2/data_dictionary.md` for provenance and validation limits.
2. **Design window**: 2021-09-01 through 2024-08-31, inclusive.
3. **Test window**: 2024-09-01 through 2026-08-31, inclusive.
4. **Baseline**: exact equal thirds in SPY, TLT and GLD.
5. **Candidate set**: 66 allocations in 10-percentage-point increments, plus the exact equal-weight baseline: 67 candidates in total.
6. **Constraints**: nonnegative initial weights summing to one; buy and hold, allowing weights to drift; no rebalancing, leverage or short selling.
7. **Selection**: keep candidates whose design total return is at least the baseline's, within 1e-12; minimize nonnegative maximum-drawdown loss magnitude, including zero.
8. **Ties**: for drawdown losses within 1e-12 of the minimum, prefer the baseline if present; otherwise prefer higher return, then ascending (SPY, TLT, GLD) weights; return ties also use 1e-12.
9. **No improvement**: retain the baseline unless the selected candidate's drawdown loss is smaller by more than 1e-12.
10. **Window start**: each window begins at its own first available common trading close, with portfolio value 100; each is a separate buy-and-hold experiment; no return from the previous day or window is included; the candidate's initial allocation is reused in the test window, and the design portfolio's ending holdings are not carried over.
11. **Valuation**: for initial weights `w` and adjusted closes `P`, portfolio value on date `t` is `100 × sum(w[i] × P[i,t] / P[i,first])`; total return is `last value / 100 − 1`; drawdown is `value / running peak − 1`; maximum drawdown is its minimum, a nonpositive number; a value closer to zero represents a smaller drawdown loss.
12. **Return convention**: return is the whole-window return, not annualized; compare candidate and baseline within the same window; design and test windows have different lengths so their total returns are not directly comparable as growth rates; keep full numeric precision and round only for display.
13. **Price convention**: adjusted-close values follow the source provider's split/distribution convention; no separate historical dividend series is reconstructed; do not deduct current fund fees again; transaction costs, slippage and taxes are excluded.

**Procedural context** (not numeric rules): this is a **retrospective holdout**, not a blinded or previously unseen market test. The recorded candidate hash proves which file was evaluated; it cannot by itself prove when a person or Agent first saw test data — any tuning after viewing test results becomes exploratory work and requires a separate label. A result that fails to improve on the baseline is a valid outcome; do not claim historical results identify a strategy that always makes money.

## Gate ledger schema (workflow output, improvement A)

Written by the Leader into `{run_folder}/gate-ledger.json` (e.g. `{repo_root}/artifacts/t3/portfolio/run/gate-ledger.json`) at every approval gate and updated in place (preserving prior gate records):

```json
{
  "schema_version": "1.0",
  "experiment": "portfolio-research-team",
  "gates": {
    "plan_approval": {
      "status": "pending | approved | rejected",
      "timestamp": "ISO-8601",
      "unresolved_issues": []
    },
    "candidate_freeze": {
      "status": "pending | approved | rejected",
      "timestamp": "ISO-8601",
      "frozen_sha256": "sha256 hex of the on-disk candidate.json",
      "approved_weights": {"SPY": 0.0, "TLT": 0.0, "GLD": 0.0},
      "unresolved_issues": []
    },
    "final_acceptance": {
      "status": "pending | approved | rejected",
      "timestamp": "ISO-8601",
      "unresolved_issues": []
    }
  }
}
```

**Evaluation pre-flight rule (mandatory)**: Step 5 refuses to run `evaluate` unless the on-disk `candidate.json` SHA-256 equals the ledger's `gates.candidate_freeze.frozen_sha256`. This makes approvals auditable beyond chat and pins the freeze to the exact file version.

## Acceptance Criteria

- All roles returned outputs matching their `## Output Schema` (no malformed responses).
- Gate ledger contains all three gates with `status: approved` and correct timestamps; `candidate_freeze.frozen_sha256` equals the on-disk candidate hash and `evaluation.json` `candidate_sha256`.
- Required outputs exist at the fixed paths: `docs/t3/portfolio/index.html` (self-contained, period-labelled, frozen weights exact) and `artifacts/t3/portfolio/t3-notes.md` (stand-alone Agent check summary + the human's three decisions verbatim, review section preserved).
- Evaluation ran only after the freeze and only with a matching hash (pre-flight enforced).
- Reviewer independently verified all four return/drawdown pairs at 1e-12, the full 67-candidate selection, the freeze/evaluation handoff, and the rendered page in a browser.
- All C-pattern gates passed or an explicit kick-back was recorded; any A-pattern disagreement surfaced verbatim in the report, none mediated by the Leader.
- Boundaries honored: no test prices opened before freeze, stdlib only, offline, no installs/commits/pushes/publishing, no overwritten artifacts.
