# Execution Guardrails

## Resource Constraints

| Item | Limit | Reason |
|---|---|---|
| `max_parallel_teammates` | 2 | The only parallel fan-out is Step 3 (baseline ∥ optimize); everything else is serial with human gates. |
| `total_wall_clock_budget` | 3 h | Upper bound for one full run including all sequential stages and the human approval wait; the human gates dominate wall-clock (approvals are human-paced, so this is a budget for agent work, not a promise of a quick run). |
| `total_token_budget` | 300k tokens | Across all roles; the review step (own from-scratch implementation + full 67-candidate enumeration + browser check) is the largest consumer; keeps one teammate from exhausting context. |
| `per_role_token_budget` | 80k tokens per worker; 100k for Reviewer | Asymmetric: the Reviewer re-derives everything independently, so it gets a larger slice than the workers; the Leader is lightweight (orchestration + ledger + note append). |
| `freeze_wait_policy` | unbounded human wait | The candidate freeze and final acceptance are human decisions; the run waits without timeout for explicit approval and never infers one. |

## Behavioral Constraints

Team-level rules — distinct from per-role Boundary which constrains a single role.

- **Leader-as-orchestrator only**: the Leader dispatches teammates, enforces gates, binds approvals to fingerprints, maintains the gate ledger, and integrates outputs. The Leader does NOT author any deliverable content (baseline, candidate, evaluation, page, Agent check summary) and does NOT compute portfolio metrics.
- **Reviewer-does-not-author**: the Independent Reviewer authors ONLY the Agent check summary. It must NOT author `candidate.json`, `evaluation.json`, or the page.
- **Workers-do-not-review**: neither worker authors the Agent check summary, and neither worker verifies the other's work — verification is the Reviewer's isolated job (A-pattern isolation is the value).
- **Stage isolation (C-pattern)**: each stage MUST NOT modify upstream stage outputs — baseline, candidate, and evaluation files are write-once artifacts; corrections go to a clearly named revision directory, never in place (see Failure Handling).
- **Pre-freeze blindness**: no member opens `inputs/test.json` or the full CSV, and no member computes any test-window result, before the candidate-freeze gate passes. The optimizer reads only `inputs/design.json` for price data.
- **Approval discipline**: approval is only an explicit human message in chat, recorded verbatim and bound to a fingerprint. Silence, a plan, or a task state never counts as approval. Undecided gates stay pending.
- **No-inference rule for decisions**: the three human decisions (plan approval, candidate freeze, acceptance) are recorded from the human's exact words; the Leader never paraphrases or fills in missing gates.
- **Preservation and no-publish**: preserve all prior work; never overwrite an existing output; no installs, no credential changes, no commits/pushes/publishing without explicit human go-ahead.
- **Contradiction handling**: when the Reviewer disagrees with an artifact, the Leader surfaces the disagreement verbatim in the Final Report. The Leader NEVER mediates, picks a winner, or averages findings — resolution is the human's call.

## Failure Handling

### (a) Teammate failure

| Failure mode | Response |
|---|---|
| Teammate timeout | Retry once (single retry only). On 2nd timeout, mark the role's section in the Final Report as `[ROLE MISSING — teammate timed out]` and proceed with the remaining roles' outputs. |
| Malformed teammate output (does not match Output Schema) | Re-dispatch with the schema explicitly inlined and a "your previous output was malformed" preamble. Max 1 retry. On 2nd malformed output, mark as `[ROLE MISSING — malformed output]` and proceed. |
| Teammate refuses to run a mandated step (e.g. optimizer claims it cannot apply the fixed selection rule) | Re-dispatch with the role's `Boundary > Mandatory` rule restated. If it still refuses, mark as `[ROLE INCONCLUSIVE]` and surface verbatim in the report. |
| Output file missing (tool refuses to overwrite; output not produced) | Check task states and tool activity before resuming — workers may still be running; do NOT restart the whole experiment or overwrite existing work. If a real error requires a correction, the Leader explains which files depend on it, records the reason, and uses a clearly named revision directory (e.g. `artifacts/t3/portfolio/run/revisions/<reason>/`). A candidate changed after evaluation must receive a new evaluation and be labeled accordingly. |
| Evaluation pre-flight mismatch (on-disk candidate SHA-256 != ledger `frozen_sha256`) | The evaluation step refuses to run. The Leader surfaces the mismatch: either the file changed (re-freeze required — never a silent override) or the ledger is stale (fix the ledger before proceeding). |

### (b) Input over-scale / environment degradation

| Trigger condition | Degraded mode |
|---|---|
| Data input missing or invalid at pre-flight (`daily_prices.csv`, `data_dictionary.md`, `fund_info.csv`) | Stop at Step 0; report the missing `required: true` item to the human; human decides whether to proceed or abort. |
| `python3` or `scripts/t3_portfolio.py` unavailable | Stop at Step 0 — the fixed rules require the stdlib-only CLI; there is no acceptable fallback implementation (the Reviewer's independent code is a check, not a substitute). |
| No browser available for the page render check | Reviewer performs a source-level check of `index.html` and records `[RENDER CHECK DEGRADED — no browser]` as an unresolved issue in the summary; the Leader surfaces this to the human, who decides whether to accept or to provide a browser. A source-code check alone cannot establish that the page displays correctly. |
| Input CSV larger than expected / windows exceed the fixed date ranges | Do not proceed: the experiment rules are fixed (design 2021-09-01..2024-08-31, test 2024-09-01..2026-08-31, common trading closes). Flag to the human — the data is not the expected input. |
| Reviewer preparation started early (before freeze) | Allowed: the Reviewer may prepare tooling and read the brief, but must NOT open test prices or compute test results until the freeze passes; the summary itself is authored only after the page exists. |

### Escalation rules

- If 50%+ of roles return `[ROLE MISSING]`, the run is **FAILED** — emit a partial report with an explicit "FAILED: insufficient role coverage" header and surface to the human.
- If `total_wall_clock_budget` is exceeded, halt all in-flight teammates, emit whatever partial outputs exist, and tag the report `INCOMPLETE: budget exceeded`.
- If `total_token_budget` is exceeded mid-run, halt new dispatches, allow in-flight to complete, emit a partial report tagged `INCOMPLETE: token budget exceeded`.
- Approval gates are human-paced and never timed out: a pending freeze or acceptance is recorded as `status: pending` in the gate ledger, not as a failure.
