# IMPROVEMENT.md — Improvement A: machine-readable gate ledger

## What changed

This skill packages the reviewed T3 portfolio-research workflow (the four-role team, the hard handoff chain, the three human approval gates, and the Reviewer's four independent checks) as a reusable Swarm Skill, and adds **Improvement A**: a machine-readable **gate ledger** plus a **hash-bound evaluation pre-flight** rule.

### The gate ledger

A JSON file (`{run_folder}/gate-ledger.json`, e.g. `{repo_root}/artifacts/t3/portfolio/run/gate-ledger.json`) is written by the Leader at **every** approval gate and updated in place:

- `plan_approval` — status, timestamp, unresolved_issues
- `candidate_freeze` — status, timestamp, **frozen_sha256**, **approved_weights**, unresolved_issues
- `final_acceptance` — status, timestamp, unresolved_issues

The exact schema is defined in [workflow.md](workflow.md) § Gate ledger schema. The ledger records, in machine-readable form, *when* each approval happened (ISO-8601 timestamp) and *what exactly* was approved (the SHA-256 of the on-disk candidate file and the approved weights).

### The evaluation pre-flight rule

Workflow Step 5 mandates that the hash-bound evaluation **refuses to run** unless the on-disk `candidate.json` SHA-256 equals the ledger's `gates.candidate_freeze.frozen_sha256`. The `evaluate` subcommand already checks the approved hash before opening the test input; the pre-flight rule ties that check to the *ledger*, not just to a chat transcript or a code constant.

## Why it helps (benefit)

1. **Auditable approvals beyond chat.** In the original workflow, the human's approvals live only in a chat transcript. The ledger gives each approval a durable, machine-readable record — status, timestamp, frozen hash, approved weights — that survives independently of conversation history and can be checked by the Reviewer or any later auditor.

2. **Addresses the retrospective-holdout limitation: "a hash proves which file, not when it was approved."** The original brief itself notes that the recorded candidate hash proves *which file* was evaluated but cannot by itself prove *when* a person or Agent first saw test data. The ledger closes part of that gap: the `candidate_freeze` entry timestamps the approval and binds it to the exact file version, so the audit trail records both *which file* (frozen_sha256) and *when* (timestamp) it was approved. Any tuning after viewing test results remains exploratory work that requires a separate label — but the boundary is now verifiable in a file, not only in chat.

3. **Stronger handoff verification.** The Reviewer's freeze/evaluation check can now compare three independent sources: the on-disk hash, the ledger's `frozen_sha256`, and `evaluation.json`'s `candidate_sha256`. A changed candidate file is caught at the evaluation pre-flight *before* any test computation, making silent overrides structurally impossible.

4. **Reusability.** Because the ledger is part of the workflow's outputs (not of any one run's chat), every future run of this skill inherits the same auditable gate discipline.

## Scope and limits

- The ledger records approvals; it does **not** record the human's reasoning or the three verbatim decisions (those remain in `t3-notes.md` as before, recorded by the Leader from chat).
- It cannot prove when test data was *first seen*; it proves when the freeze was approved and to which file version it was bound. That is exactly the limitation the original brief names, and the improvement narrows — not fully removes — it.
