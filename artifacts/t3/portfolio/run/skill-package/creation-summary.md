# Skill Package — creation record (portfolio-research-team)

Package path: `skills/portfolio-research-team/` (repo-relative; source copy, not installed).
Created: 2026-12-12 by skill-packager, following swarmskill-creator (CREATE mode, full Markdown spec output shape — no scripts/workflow.py).

## File list

- `SKILL.md` — frontmatter (name/description/version/kind/roles + data), `## Workflow` (0–9, pre-flight first), `## Roles`, `## Files`
- `roles/team-leader.md` — orchestrator; motto, Success Criteria, Boundary (Forbidden+Mandatory), Output Schema, Inline Persona
- `roles/baseline-eval-worker.md` — baseline-design.json + evaluation.json owner
- `roles/optimizer-page-worker.md` — candidate.json + page owner
- `roles/reviewer.md` — independent verifier (four checks) + Agent check summary author
- `workflow.md` — mermaid Overview, Detailed Steps (executor/input/output/serial-parallel/quality gate per step), 13 fixed rules, gate ledger schema, evaluation pre-flight, Final Report Format, Acceptance Criteria
- `bind.md` — Resource Constraints, Behavioral Constraints (Leader-does-not-author, Reviewer-does-not-author, pre-freeze blindness), Failure Handling (teammate failure + input over-scale + revision-dir rule)
- `dependencies.yaml` — data (3 files), skills `[]` (scan confirmed none apply), tools (python3, scripts/t3_portfolio.py, browser)
- `IMPROVEMENT.md` — Improvement A (gate ledger + evaluation pre-flight) and its benefit

## Validator

Command: `/opt/anaconda3/bin/python3 <swarmskill-creator>/scripts/validate_swarmskill.py skills/portfolio-research-team/`
(PyYAML 6.0.2 available in the Anaconda Python at /opt/anaconda3; no install performed.)

Final run output:

```
Validating Swarm Skill: /Users/lokkanfung/Documents/finance-ai-mini-demo1/skills/portfolio-research-team

[PASS] 0 warning(s), 0 error(s).
```

Exit status: **0** (PASS). Full output: `validator-output.txt` in this directory.

## Creation summary

- **Pattern**: C+A mixed — specialization pipeline with hard handoffs and quality gates (C), plus an adversarial independent Reviewer at the final gate (A).
- **Roles**: 4 (team-leader, baseline-eval-worker, optimizer-page-worker, reviewer).
- **Validator**: PASS.
- **Stage 0 justification** (one paragraph): the reviewed T3 workflow is a specialization pipeline with hard handoffs (prepare → baseline ∥ optimize → freeze → evaluate → page → review) where blurring stage boundaries causes regressions — e.g. an optimizer reading test data before the freeze, or an evaluator running before the approval gate; it also carries an adversarial blind spot, since a single agent that selects a candidate, evaluates it and then verifies its own selection converges and cannot catch its own rule-application errors. The C+A team keeps workers isolated by ownership and adds an independent Reviewer that re-derives all four return/drawdown pairs and re-enumerates all 67 candidates from scratch.

## Manual compliance checks (compliance-checklist Part B)

- B1 Mottos distinctive: yes — Leader (fingerprints/verbatim), baseline worker (1e-12 baseline/evaluation), optimizer (67 candidates/page), reviewer (independent recomputation); shuffle test passes.
- B2 Boundary Forbidden+Mandatory both present per role, sibling territories named: yes.
- B3 Inline Personas self-contained with input placeholders + exact output format: yes.
- B4 Quality gates have teeth (schema/count/hash-based pass criteria + specific fail actions): yes.
- B5 Bind numbers match workflow (max_parallel_teammates=2 = Step 3 fan-out; budgets sized for review-heavy pipeline): yes.
- B6 Failure handling covers (a) teammate failure and (b) input over-scale/degradation: yes.
- B7 dependencies.yaml purpose lines user-facing: yes.
- B8 Description is a real trigger with WHAT/WHEN/NOT, no synonyms, no numeric thresholds, ≤500 chars: yes (492).
- B12 Semantic success (gate ledger statuses + hash equality, not just schema shape): yes.

## Exclusions honored

- No secrets/credentials, no personal absolute paths (verified by grep: none under package).
- No past answers / past approvals: the three decisions from this run appear only as the gate *structure* (plan_approval / candidate_freeze / final_acceptance with placeholder values); no actual hashes, weights, or verbatim chat words are embedded.
- No installs, commits, pushes, or publishing performed; existing T3 artifacts untouched (only the new `run/skill-package/` records were added).

## Open issues

- None blocking. Note: the validator was run with `/opt/anaconda3/bin/python3` because the system `python3` (3.9.6) lacks PyYAML; no package was installed to satisfy the dependency.
