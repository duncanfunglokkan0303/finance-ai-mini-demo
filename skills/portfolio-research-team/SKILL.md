---
name: portfolio-research-team
description: |
  Specialization pipeline (Leader + baseline/evaluation worker + optimizer/page worker + Reviewer) running a fixed-rule SPY/TLT/GLD design/test experiment with human approval gates, hash-bound evaluation and independent review.
  Use when you need to plan, run and review a portfolio experiment with a retrospective holdout, a frozen candidate allocation and reproducible evidence.
  Do NOT use for live trading advice, backtesting with unfixed rules, or experiments that skip human approval gates.
version: "0.1"
kind: swarm-skill
data:
  - data/t2/daily_prices.csv
  - data/t2/data_dictionary.md
  - data/t2/fund_info.csv
roles:
  - id: team-leader
    kind: ai_agent
    purpose: "Pipeline orchestrator: enforces approval gates, binds approvals to file fingerprints, maintains the gate ledger, records human decisions verbatim."
    skills: []
    tools: [python3]
  - id: baseline-eval-worker
    kind: ai_agent
    purpose: "Owns baseline-design.json and evaluation.json: prepares inputs, computes the equal-thirds design baseline, evaluates the frozen candidate post-freeze."
    skills: []
    tools: [python3, scripts/t3_portfolio.py]
  - id: optimizer-page-worker
    kind: ai_agent
    purpose: "Owns candidate.json and the static page: runs the design-only 67-candidate search with the fixed selection rule, then builds the self-contained page."
    skills: []
    tools: [python3, scripts/t3_portfolio.py]
  - id: reviewer
    kind: ai_agent
    purpose: "Independent verifier: recomputes the four return/drawdown pairs, re-enumerates the 67 candidates, checks handoff and render, authors the summary."
    skills: []
    tools: [python3, browser]
---

# Portfolio Research Team

A 4-role **C+A mixed** team (specialization pipeline with an adversarial review gate). It runs the fixed T3 portfolio experiment — a retrospective design/test holdout on SPY/TLT/GLD — with hard sequential handoffs, three human approval gates (plan approval, hash-bound candidate freeze, final acceptance), and an Independent Reviewer that re-derives every number from scratch. This solves the single-agent failure mode where one agent selects, evaluates and verifies its own work, letting stage boundaries blur and self-review converge.

## Workflow

0. **Pre-flight: check dependencies** — read [dependencies.yaml](dependencies.yaml) and verify `python3` (stdlib only, offline), `scripts/t3_portfolio.py` (subcommands prepare/baseline/optimize/evaluate/page), a browser for the page render check, and the fixed data inputs declared in the frontmatter (`data/t2/daily_prices.csv`, `data/t2/data_dictionary.md`, `data/t2/fund_info.csv`). Report missing items: `required: true` = likely fails without it; **the human decides** go/no-go.

1. **Plan approval gate** — Leader presents the plan (gate order, owners, dependencies, boundaries); the human approves explicitly in chat. The Leader writes `plan_approval` into `{run_folder}/gate-ledger.json`. See [workflow.md](workflow.md) Step 1 and the gate ledger schema.

2. **Prepare inputs** — Baseline & Evaluation Worker runs `prepare` to split the fixed CSV into `inputs/design.json`, `inputs/test.json`, `inputs/manifest.json`. No evaluation happens yet.

3. **Design-only baseline ∥ optimize** — Baseline & Evaluation Worker computes `baseline-design.json` (exact equal thirds) in parallel with Optimizer & Page Worker producing `candidate.json` (67-candidate fixed-rule search, own equal-weight baseline for selection, printed SHA-256). Both read only `inputs/design.json`. Stop here.

4. **Candidate freeze gate (hash-bound)** — Leader presents weights/rules/design evidence; the human approves in chat; the Leader binds the approval to the printed SHA-256 of the on-disk file and writes `candidate_freeze` (with `frozen_sha256` and `approved_weights`) into the gate ledger.

5. **Hash-bound evaluate** — Baseline & Evaluation Worker verifies the on-disk candidate SHA-256 equals the ledger's `frozen_sha256` (**pre-flight: refuses to run otherwise**), then evaluates the frozen candidate on the test window → `evaluation.json`.

6. **Integrate static page** — Optimizer & Page Worker builds the self-contained `docs/t3/portfolio/index.html` (weights, design/test comparison, test portfolio-value + drawdown curves, interpretation, sources, limitations, and a condition/limitation that could change the conclusion; period labels on every performance number; frozen weights exact).

7. **Independent review** — Reviewer recomputes all four return/drawdown pairs at 1e-12, re-enumerates the 67 candidates, checks the freeze/evaluation handoff, opens the page in a browser, and authors the Agent check summary in `artifacts/t3/portfolio/t3-notes.md`.

8. **Final acceptance gate + note completion** — Leader appends the human's three decisions (verbatim) to `t3-notes.md`, preserving the review section; the human accepts or requests a targeted revision; the Leader writes `final_acceptance` into the gate ledger.

9. **Final: emit completion report** — Leader enforces the gates (C-pattern) and surfaces any Reviewer disagreement verbatim (A-pattern; never mediated). See the Final Report Format in [workflow.md](workflow.md) Step 9.

## Roles

| id | Purpose | When dispatched | Input | Key dependencies | Role file |
|---|---|---|---|---|---|
| team-leader | Orchestrator: gates, fingerprints, ledger, verbatim decisions | Every run (continuous) | Team plan, human chat approvals, design outputs, reviewer summary | python3 (hash + ledger) | [roles/team-leader.md](roles/team-leader.md) |
| baseline-eval-worker | Baseline + post-freeze evaluation | Steps 2, 3, 5 | fixed CSV, design.json, test.json (post-freeze), frozen hash + ledger | python3, scripts/t3_portfolio.py | [roles/baseline-eval-worker.md](roles/baseline-eval-worker.md) |
| optimizer-page-worker | Candidate search + page | Steps 3, 6 | design.json; baseline + evaluation (post-freeze) | python3, scripts/t3_portfolio.py | [roles/optimizer-page-worker.md](roles/optimizer-page-worker.md) |
| reviewer | Independent verification + check summary | Step 7 | all committed JSON inputs, frozen hash + ledger, page | python3, browser | [roles/reviewer.md](roles/reviewer.md) |

> Before dispatching each teammate, read the corresponding role file and extract the `## Inline Persona for Teammate` section — paste it directly into the dispatch prompt. Most adopting agents do NOT auto-load role files for teammates.

## Files

| File | What it contains | When to read |
|---|---|---|
| [workflow.md](workflow.md) | Mermaid diagram, step-by-step protocol (executor/input/output/serial-parallel/quality gate per step), the 13 fixed experiment rules, gate ledger schema, evaluation pre-flight, Final Report format | Before first dispatch — the complete playbook |
| [bind.md](bind.md) | Resource limits, behavioral constraints (Leader-does-not-author, Reviewer-does-not-author, pre-freeze blindness), failure handling and degraded modes, revision-dir rule | When hitting limits, handling failures, or needing degraded-mode rules |
| [roles/*.md](roles/) | Per-role identity, success criteria, boundary, output schema, Inline Persona for Teammate | Before dispatching each teammate — extract Inline Persona |
| [dependencies.yaml](dependencies.yaml) | Required data, skills and tools to run | **Startup** — verify deps, report missing items, human decides go/no-go |
| [IMPROVEMENT.md](IMPROVEMENT.md) | Improvement A: machine-readable gate ledger + evaluation pre-flight, and its benefit | When reviewing what this skill adds over the original workflow |
