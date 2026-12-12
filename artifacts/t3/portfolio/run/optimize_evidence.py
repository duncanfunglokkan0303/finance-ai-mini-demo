#!/usr/bin/env python3
"""Independent design-only selection evidence for the T3 candidate freeze.

Reads ONLY artifacts/t3/portfolio/inputs/design.json (never test.json / the CSV).
Recomputes its own equal-weight baseline and enumerates all 67 candidates,
applies the fixed selection rule, and cross-checks the result against
artifacts/t3/portfolio/candidate.json (weights, metrics, SHA-256).

Python 3 stdlib only; offline; full precision (math.fsum); round only for display.
Writes:
  artifacts/t3/portfolio/run/optimize-evidence.json  (machine-readable evidence)
  artifacts/t3/portfolio/run/optimize-evidence.md   (freeze-presentation evidence)
"""
import hashlib
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]          # repo root
DESIGN = REPO / "artifacts/t3/portfolio/inputs/design.json"
CANDIDATE = REPO / "artifacts/t3/portfolio/candidate.json"
EVIDENCE_JSON = REPO / "artifacts/t3/portfolio/run/optimize-evidence.json"
EVIDENCE_MD = REPO / "artifacts/t3/portfolio/run/optimize-evidence.md"

EPS = 1e-12
TICKERS = ("SPY", "TLT", "GLD")
BASELINE = {t: 1.0 / 3.0 for t in TICKERS}


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_json(path: Path):
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), raw


def backtest(data, weights):
    """Fixed initial units normalized at the first price in the window."""
    prices, dates = data["prices"], data["dates"]
    nav = [100 * math.fsum(weights[t] * (prices[t][i] / prices[t][0]) for t in TICKERS)
           for i in range(len(dates))]
    nav[0] = 100.0
    peak = nav[0]
    curve = []
    for day, value in zip(dates, nav):
        peak = max(peak, value)
        curve.append({"date": day, "nav": value, "drawdown": value / peak - 1})
    return {"weights": dict(weights),
            "metrics": {"total_return": nav[-1] / 100 - 1,
                        "max_drawdown": min(pt["drawdown"] for pt in curve)},
            "curve": curve}


def candidates():
    grid = [{"SPY": a / 10.0, "TLT": b / 10.0, "GLD": (10 - a - b) / 10.0}
            for a in range(11) for b in range(11 - a)]
    return grid + [dict(BASELINE)]


def fmt_weights(w):
    return "{" + ", ".join(f"{t}: {w[t]:g}" for t in TICKERS) + "}"


def main():
    if not DESIGN.exists():
        sys.exit("design.json missing; prepare must run first")
    if CANDIDATE.exists():
        cand, cand_raw = read_json(CANDIDATE)
        print(f"Cross-check target present: {CANDIDATE.name} "
              f"sha256={sha256_bytes(cand_raw)}")
    else:
        sys.exit("candidate.json missing; run the optimize command first")

    data, design_raw = read_json(DESIGN)
    design_sha = sha256_bytes(design_raw)

    baseline_result = backtest(data, BASELINE)
    results = [backtest(data, w) for w in candidates()]
    assert len(results) == 67, len(results)

    baseline_return = baseline_result["metrics"]["total_return"]
    baseline_dd = baseline_result["metrics"]["max_drawdown"]

    eligible = [r for r in results
                if r["metrics"]["total_return"] >= baseline_return - EPS]
    minimum_loss = min(-r["metrics"]["max_drawdown"] for r in eligible)
    ties = [r for r in eligible
            if -r["metrics"]["max_drawdown"] <= minimum_loss + EPS]
    equal_tie = [r for r in ties if r["weights"] == BASELINE]
    if equal_tie:
        selected = equal_tie[0]
        tie_rule = "prefer baseline (present in ties)"
    else:
        highest_return = max(r["metrics"]["total_return"] for r in ties)
        return_ties = [r for r in ties
                       if r["metrics"]["total_return"] >= highest_return - EPS]
        selected = min(return_ties, key=lambda r: tuple(r["weights"][t] for t in TICKERS))
        tie_rule = "higher return, then ascending SPY/TLT/GLD weights"
    improved = selected["metrics"]["max_drawdown"] > baseline_dd + EPS
    if not improved:
        selected = baseline_result
        fallback = ("Retained equal-weight baseline: selected drawdown loss "
                    "not smaller by more than 1e-12.")
    else:
        fallback = ("No fallback: selected candidate improves design max-drawdown "
                    "by more than 1e-12.")

    # ---- cross-check against candidate.json ----------------------------------
    cand_weights = cand["weights"]
    cand_metrics = cand["metrics"]
    checks = {
        "candidate_sha256_matches_printed": sha256_bytes(cand_raw)
            == "03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095",
        "candidate_weights_match_selection": cand_weights == selected["weights"],
        "candidate_metrics_match_selection": cand_metrics == selected["metrics"],
        "candidate_design_sha256_matches_input": cand.get("design_sha256") == design_sha,
        "candidate_count_is_67": cand.get("candidate_count") == 67,
        "eligible_count_matches": cand.get("eligible_count") == len(eligible),
        "selection_message_consistent": (
            cand.get("selection_message", "").startswith(
                "Selected a design-period improvement") == improved),
    }
    failed = [k for k, v in checks.items() if not v]
    if failed:
        sys.exit("CROSS-CHECK FAILED: " + ", ".join(failed))
    print("Cross-check OK: candidate.json consistent with independent selection.")

    # ---- write evidence ------------------------------------------------------
    eligible_rows = [{"weights": r["weights"],
                      "total_return": r["metrics"]["total_return"],
                      "max_drawdown": r["metrics"]["max_drawdown"]}
                     for r in sorted(eligible,
                                     key=lambda r: tuple(r["weights"][t] for t in TICKERS))]
    tie_rows = [{"weights": r["weights"],
                 "total_return": r["metrics"]["total_return"],
                 "max_drawdown": r["metrics"]["max_drawdown"]}
                for r in sorted(ties,
                                key=lambda r: tuple(r["weights"][t] for t in TICKERS))]

    evidence = {
        "version": 1,
        "kind": "optimize-selection-evidence",
        "generated_by": "optimize_evidence.py (design-only, stdlib)",
        "design_sha256": design_sha,
        "design_period": data["period"],
        "rule_eps": EPS,
        "baseline_weights": BASELINE,
        "baseline_metrics": baseline_result["metrics"],
        "candidate_count": len(results),
        "eligible_count": len(eligible),
        "eligible": eligible_rows,
        "minimum_drawdown_loss": minimum_loss,
        "tie_count": len(ties),
        "ties": tie_rows,
        "tie_rule_applied": tie_rule,
        "selected_weights": selected["weights"],
        "selected_metrics": selected["metrics"],
        "improved_design_drawdown": improved,
        "fallback": fallback,
        "cross_checks": checks,
        "candidate_sha256": sha256_bytes(cand_raw),
    }

    # no-overwrite guard (per team constraint: refuse to overwrite existing outputs)
    for path in (EVIDENCE_JSON, EVIDENCE_MD):
        if path.exists():
            sys.exit(f"Refusing to overwrite existing evidence file: {path}")

    EVIDENCE_JSON.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    lines = []
    lines.append("# T3 candidate selection evidence (design-only)")
    lines.append("")
    lines.append(f"- Design input: `{DESIGN.relative_to(REPO)}`")
    lines.append(f"- design.json SHA-256: `{design_sha}`")
    lines.append(f"- Design period: requested {data['period']['requested_start']}.."
                 f"{data['period']['requested_end']}; actual first {data['dates'][0]}, "
                 f"last {data['dates'][-1]}; observations {len(data['dates'])}")
    lines.append("")
    lines.append("## Fixed selection rule (applied independently, EPS=1e-12)")
    lines.append("")
    lines.append("1. Baseline = exact equal thirds SPY/TLT/GLD (computed by this script, "
                 "not read from the Baseline worker's file).")
    lines.append(f"2. Eligible: design total return >= baseline ({baseline_return!r}) - EPS; "
                 f"count = {len(eligible)}.")
    lines.append(f"3. Minimize nonnegative max-drawdown loss magnitude; minimum loss = "
                 f"{minimum_loss!r}.")
    lines.append(f"4. Ties (loss within 1e-12 of minimum): count = {len(ties)}; "
                 f"tie-break applied: {tie_rule}.")
    lines.append(f"5. Fallback: {fallback}")
    lines.append("")
    lines.append("## Baseline (equal thirds)")
    lines.append("")
    lines.append(f"- weights: {fmt_weights(BASELINE)}")
    lines.append(f"- design total_return: {baseline_result['metrics']['total_return']!r} "
                 f"(decimal fraction)")
    lines.append(f"- design max_drawdown: {baseline_result['metrics']['max_drawdown']!r}")
    lines.append("")
    lines.append("## Selected candidate")
    lines.append("")
    lines.append(f"- weights: {fmt_weights(selected['weights'])}")
    lines.append(f"- design total_return: {selected['metrics']['total_return']!r}")
    lines.append(f"- design max_drawdown: {selected['metrics']['max_drawdown']!r}")
    lines.append(f"- improved design drawdown (beyond 1e-12): {improved}")
    lines.append(f"- candidate.json SHA-256: `{sha256_bytes(cand_raw)}`")
    lines.append("")
    lines.append("## Eligible set (weights sorted ascending SPY/TLT/GLD; "
                 "decimal-fraction metrics)")
    lines.append("")
    lines.append("| SPY | TLT | GLD | total_return | max_drawdown |")
    lines.append("|---|---|---|---|---|")
    for r in eligible_rows:
        w = r["weights"]
        lines.append(f"| {w['SPY']:g} | {w['TLT']:g} | {w['GLD']:g} | "
                     f"{r['total_return']!r} | {r['max_drawdown']!r} |")
    lines.append("")
    lines.append("## Drawdown-loss ties (within 1e-12 of minimum)")
    lines.append("")
    lines.append("| SPY | TLT | GLD | total_return | max_drawdown |")
    lines.append("|---|---|---|---|---|")
    for r in tie_rows:
        w = r["weights"]
        lines.append(f"| {w['SPY']:g} | {w['TLT']:g} | {w['GLD']:g} | "
                     f"{r['total_return']!r} | {r['max_drawdown']!r} |")
    lines.append("")
    lines.append("## Cross-checks against candidate.json")
    lines.append("")
    for k, v in checks.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## Reproduction command")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 scripts/t3_portfolio.py optimize \\")
    lines.append("  --design artifacts/t3/portfolio/inputs/design.json \\")
    lines.append("  --out artifacts/t3/portfolio/candidate.json")
    lines.append("```")
    lines.append("")
    EVIDENCE_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {EVIDENCE_JSON.relative_to(REPO)}")
    print(f"Wrote {EVIDENCE_MD.relative_to(REPO)}")
    print("Selected:", fmt_weights(selected["weights"]),
          "sha256=" + sha256_bytes(cand_raw))


if __name__ == "__main__":
    main()
