#!/usr/bin/env python3
"""Independent Reviewer check for the T3 portfolio experiment.

Written from scratch for the review (stdlib only, offline). It deliberately
does NOT import or reuse scripts/t3_portfolio.py: the point is to re-derive
every number from the committed JSON artifacts with an independent
implementation, so a shared bug in the starter tool would be caught by a
disagreement here.

Reads only committed artifacts under artifacts/t3/portfolio/:
  inputs/design.json, inputs/test.json, baseline-design.json,
  candidate.json, evaluation.json (evaluation.json once it exists).

Checks performed:
  1. All four return/drawdown pairs (baseline & frozen candidate x design & test).
  2. Full 67-candidate design enumeration: eligibility, selection (minimize
     nonnegative max-drawdown loss), tie-breaks (baseline first, higher return,
     ascending SPY/TLT/GLD), and the no-improvement fallback.
  3. Freeze/evaluation handoff: on-disk candidate.json SHA-256 vs the approved
     frozen hash; evaluation.json's recorded candidate_sha256 vs on-disk bytes.

Exit code 0 = all checks passed; 1 = at least one disagreement.
"""

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path("/Users/lokkanfung/Documents/finance-ai-mini-demo1")
ART = ROOT / "artifacts" / "t3" / "portfolio"
APPROVED_CANDIDATE_SHA256 = "03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095"
EPS = 1e-12
TICKERS = ("SPY", "TLT", "GLD")
BASELINE = {t: 1.0 / 3.0 for t in TICKERS}

failures = []
notes = []


def sha256_of_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def load_json(path):
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), raw


def fsum(values):
    """Exact-ish sum using math.fsum, matching the tool's convention."""
    return math.fsum(values)


def backtest(data, weights):
    """Independent re-implementation of the fixed buy-and-hold math.

    nav[t] = 100 * sum_i w_i * P_i[t] / P_i[first]; nav[0] forced to 100.
    total_return = nav[-1]/100 - 1; max_drawdown = min(drawdown).
    """
    prices = data["prices"]
    dates = data["dates"]
    n = len(dates)
    nav = [
        100.0 * fsum(weights[t] * (prices[t][i] / prices[t][0]) for t in TICKERS)
        for i in range(n)
    ]
    nav[0] = 100.0
    peak = nav[0]
    drawdowns = []
    for value in nav:
        peak = max(peak, value)
        drawdowns.append(value / peak - 1.0)
    total_return = nav[-1] / 100.0 - 1.0
    max_drawdown = min(drawdowns)
    return {
        "total_return": total_return,
        "max_drawdown": max_drawdown,
        "nav_first": nav[0],
        "nav_last": nav[-1],
        "min_drawdown_date": dates[drawdowns.index(max_drawdown)],
        "curve_len": n,
        "first_date": dates[0],
        "last_date": dates[-1],
    }


def close(a, b, tol=EPS):
    return abs(a - b) <= tol


def candidates():
    """66 long-only 10%-grid triples plus the exact equal-weight baseline."""
    grid = [
        {"SPY": a / 10.0, "TLT": b / 10.0, "GLD": (10 - a - b) / 10.0}
        for a in range(11)
        for b in range(11 - a)
    ]
    return grid + [dict(BASELINE)]


def grid_label(w):
    return "SPY %.1f / TLT %.1f / GLD %.1f" % (
        round(w["SPY"], 1), round(w["TLT"], 1), round(w["GLD"], 1),
    )


def my_nav_at(data, weights, index):
    prices = data["prices"]
    return 100.0 * fsum(weights[t] * (prices[t][index] / prices[t][0]) for t in TICKERS)


def run_candidate_selection(design):
    """Independent re-run of the fixed selection rule over all 67 candidates."""
    base = backtest(design, BASELINE)
    base_return = base["total_return"]
    base_dd = base["max_drawdown"]
    results = []
    for w in candidates():
        r = backtest(design, w)
        results.append({"weights": w, **r})
    eligible = [r for r in results if r["total_return"] >= base_return - EPS]
    minimum_loss = min(-r["max_drawdown"] for r in eligible)
    ties = [r for r in eligible if -r["max_drawdown"] <= minimum_loss + EPS]
    equal_ties = [r for r in ties if all(close(r["weights"][t], BASELINE[t]) for t in TICKERS)]
    if equal_ties:
        selected = equal_ties[0]
    else:
        highest_return = max(r["total_return"] for r in ties)
        return_ties = [r for r in ties if r["total_return"] >= highest_return - EPS]
        selected = min(return_ties, key=lambda r: tuple(r["weights"][t] for t in TICKERS))
    improved = selected["max_drawdown"] > base_dd + EPS
    final = selected if improved else {
        "weights": dict(BASELINE), "total_return": base_return,
        "max_drawdown": base_dd,
    }
    return {
        "baseline": base,
        "results": results,
        "eligible_count": len(eligible),
        "minimum_loss": minimum_loss,
        "tie_count": len(ties),
        "ties": [{"weights": r["weights"], "total_return": r["total_return"],
                  "max_drawdown": r["max_drawdown"]} for r in ties],
        "selected_pre_fallback": selected,
        "improved": improved,
        "final": final,
    }


def check_four_pairs():
    design, _ = load_json(ART / "inputs" / "design.json")
    test, _ = load_json(ART / "inputs" / "test.json")
    base_design, _ = load_json(ART / "baseline-design.json")
    candidate, _ = load_json(ART / "candidate.json")

    cand_w = {t: candidate["weights"][t] for t in TICKERS}

    my_base_d = backtest(design, BASELINE)
    my_cand_d = backtest(design, cand_w)
    notes.append("Design baseline  (independent): return=%.12g dd=%.12g" % (
        my_base_d["total_return"], my_base_d["max_drawdown"]))
    notes.append("Design candidate (independent): return=%.12g dd=%.12g" % (
        my_cand_d["total_return"], my_cand_d["max_drawdown"]))

    art_base_d = base_design["metrics"]
    art_cand_d = candidate["metrics"]
    if close(my_base_d["total_return"], art_base_d["total_return"]) and close(
            my_base_d["max_drawdown"], art_base_d["max_drawdown"]):
        notes.append("PASS baseline-design metrics match (within 1e-12).")
    else:
        failures.append("baseline-design metrics disagree: mine %.12g/%.12g vs artifact %.12g/%.12g" % (
            my_base_d["total_return"], my_base_d["max_drawdown"],
            art_base_d["total_return"], art_base_d["max_drawdown"]))
    if close(my_cand_d["total_return"], art_cand_d["total_return"]) and close(
            my_cand_d["max_drawdown"], art_cand_d["max_drawdown"]):
        notes.append("PASS candidate design metrics match (within 1e-12).")
    else:
        failures.append("candidate design metrics disagree: mine %.12g/%.12g vs artifact %.12g/%.12g" % (
            my_cand_d["total_return"], my_cand_d["max_drawdown"],
            art_cand_d["total_return"], art_cand_d["max_drawdown"]))

    for i, row in enumerate(base_design["curve"]):
        if not close(row["nav"], my_nav_at(design, BASELINE, i)):
            failures.append("baseline-design nav mismatch at index %d (%s): %r" % (
                i, row["date"], row["nav"]))
            break
    else:
        notes.append("PASS baseline-design curve nav matches at all %d points." % len(base_design["curve"]))
    for i, row in enumerate(candidate["curve"]):
        if not close(row["nav"], my_nav_at(design, cand_w, i)):
            failures.append("candidate curve nav mismatch at index %d (%s): %r" % (
                i, row["date"], row["nav"]))
            break
    else:
        notes.append("PASS candidate curve nav matches at all %d points." % len(candidate["curve"]))

    my_base_t = backtest(test, BASELINE)
    my_cand_t = backtest(test, cand_w)
    notes.append("Test baseline  (independent): return=%.12g dd=%.12g" % (
        my_base_t["total_return"], my_base_t["max_drawdown"]))
    notes.append("Test candidate (independent): return=%.12g dd=%.12g" % (
        my_cand_t["total_return"], my_cand_t["max_drawdown"]))

    ev_path = ART / "evaluation.json"
    if ev_path.exists():
        ev, _ = load_json(ev_path)
        eb, ec = ev["baseline"]["metrics"], ev["candidate"]["metrics"]
        if close(my_base_t["total_return"], eb["total_return"]) and close(
                my_base_t["max_drawdown"], eb["max_drawdown"]):
            notes.append("PASS evaluation.json baseline test metrics match.")
        else:
            failures.append("evaluation baseline test metrics disagree: mine %.12g/%.12g vs artifact %.12g/%.12g" % (
                my_base_t["total_return"], my_base_t["max_drawdown"],
                eb["total_return"], eb["max_drawdown"]))
        if close(my_cand_t["total_return"], ec["total_return"]) and close(
                my_cand_t["max_drawdown"], ec["max_drawdown"]):
            notes.append("PASS evaluation.json candidate test metrics match.")
        else:
            failures.append("evaluation candidate test metrics disagree: mine %.12g/%.12g vs artifact %.12g/%.12g" % (
                my_cand_t["total_return"], my_cand_t["max_drawdown"],
                ec["total_return"], ec["max_drawdown"]))
        for i, row in enumerate(ev["baseline"]["curve"]):
            if not close(row["nav"], my_nav_at(test, BASELINE, i)):
                failures.append("evaluation baseline test curve nav mismatch at %d (%s)" % (i, row["date"]))
                break
        else:
            notes.append("PASS evaluation.json baseline test curve nav matches at all points.")
        for i, row in enumerate(ev["candidate"]["curve"]):
            if not close(row["nav"], my_nav_at(test, cand_w, i)):
                failures.append("evaluation candidate test curve nav mismatch at %d (%s)" % (i, row["date"]))
                break
        else:
            notes.append("PASS evaluation.json candidate test curve nav matches at all points.")
    else:
        notes.append("evaluation.json not present yet -- test cross-check deferred (independent values above).")

    return {
        "design": {"baseline": my_base_d, "candidate": my_cand_d},
        "test": {"baseline": my_base_t, "candidate": my_cand_t},
    }


def check_handoff():
    candidate_raw = (ART / "candidate.json").read_bytes()
    on_disk = sha256_of_bytes(candidate_raw)
    notes.append("On-disk candidate.json SHA-256: %s" % on_disk)
    if on_disk == APPROVED_CANDIDATE_SHA256:
        notes.append("PASS on-disk candidate.json matches approved frozen hash.")
    else:
        failures.append("On-disk candidate.json hash %s != approved %s" % (
            on_disk, APPROVED_CANDIDATE_SHA256))
    ev_path = ART / "evaluation.json"
    if ev_path.exists():
        ev, _ = load_json(ev_path)
        rec = ev.get("candidate_sha256")
        notes.append("evaluation.json candidate_sha256: %s" % rec)
        if rec == on_disk == APPROVED_CANDIDATE_SHA256:
            notes.append("PASS evaluation.json hash == on-disk hash == approved hash.")
        elif rec == on_disk:
            notes.append("WARNING evaluation.json matches on-disk but not the approved hash -- flag.")
        else:
            failures.append("evaluation.json candidate_sha256 %s != on-disk %s" % (rec, on_disk))
        ev_cand_w = {t: ev["candidate"]["weights"][t] for t in TICKERS}
        cand_w = json.loads(candidate_raw.decode())["weights"]
        if all(close(ev_cand_w[t], cand_w[t]) for t in TICKERS):
            notes.append("PASS evaluation used exactly the frozen candidate weights.")
        else:
            failures.append("evaluation candidate weights differ from candidate.json.")
    else:
        notes.append("evaluation.json not present yet -- handoff cross-check deferred.")


def check_manifest():
    manifest, _ = load_json(ART / "inputs" / "manifest.json")
    for name, expected in manifest["files"].items():
        raw = (ART / "inputs" / name).read_bytes()
        got = sha256_of_bytes(raw)
        status = "PASS" if got == expected else "FAIL"
        if status == "FAIL":
            failures.append("manifest input %s hash mismatch: %s != %s" % (name, got, expected))
        notes.append("%s manifest %s hash %s" % (status, name, got))
    for f, label in (("baseline-design.json", "baseline-design"), ("candidate.json", "candidate")):
        d, _ = load_json(ART / f)
        if d.get("design_sha256") != manifest["files"]["design.json"]:
            failures.append("%s design_sha256 %s != manifest design.json %s" % (
                label, d.get("design_sha256"), manifest["files"]["design.json"]))
        else:
            notes.append("PASS %s design_sha256 == manifest design.json hash." % label)


def main():
    design, _ = load_json(ART / "inputs" / "design.json")
    print("=" * 72)
    print("INDEPENDENT REVIEWER CHECK -- four pairs + 67-candidate selection + handoff")
    print("=" * 72)

    print("\n[1] Four return/drawdown pairs (independent implementation)")
    pairs = check_four_pairs()
    for win in ("design", "test"):
        for which in ("baseline", "candidate"):
            m = pairs[win][which]
            print("  %-9s %-9s return=%+.12f  maxdd=%+.12f  [%s .. %s]"
                  % (win, which, m["total_return"], m["max_drawdown"],
                     m["first_date"], m["last_date"]))

    print("\n[2] Handoff / hash checks")
    check_handoff()
    check_manifest()

    print("\n[3] Full 67-candidate design selection check")
    sel = run_candidate_selection(design)
    print("  Baseline:  return=%+.12f  maxdd=%+.12f" % (
        sel["baseline"]["total_return"], sel["baseline"]["max_drawdown"]))
    print("  Candidates enumerated: %d (66 grid + baseline)" % len(sel["results"]))
    print("  Eligible (return >= baseline - 1e-12): %d" % sel["eligible_count"])
    print("  Minimum nonnegative loss: %g" % sel["minimum_loss"])
    print("  Ties within 1e-12 of min loss: %d" % sel["tie_count"])
    for t in sel["ties"]:
        print("    tie: %s  return=%+.12f  maxdd=%+.12f" % (
            grid_label(t["weights"]), t["total_return"], t["max_drawdown"]))
    sel_pre = sel["selected_pre_fallback"]
    print("  Selected pre-fallback: %s  return=%+.12f  maxdd=%+.12f" % (
        grid_label(sel_pre["weights"]), sel_pre["total_return"], sel_pre["max_drawdown"]))
    print("  Improved vs baseline (loss strictly smaller by >1e-12): %s" % sel["improved"])
    fin = sel["final"]
    print("  FINAL after fallback: %s  return=%+.12f  maxdd=%+.12f" % (
        grid_label(fin["weights"]), fin["total_return"], fin["max_drawdown"]))

    candidate, _ = load_json(ART / "candidate.json")
    cw = candidate["weights"]
    if all(close(fin["weights"][t], cw[t]) for t in TICKERS):
        notes.append("PASS selection final weights == candidate.json weights.")
    else:
        failures.append("Selection final weights %s != candidate.json %s" % (fin["weights"], cw))
    if sel["eligible_count"] != candidate.get("eligible_count"):
        failures.append("eligible_count %d != candidate.json %s" % (
            sel["eligible_count"], candidate.get("eligible_count")))
    else:
        notes.append("PASS eligible_count == candidate.json (%d)." % sel["eligible_count"])
    if close(fin["total_return"], candidate["metrics"]["total_return"]) and close(
            fin["max_drawdown"], candidate["metrics"]["max_drawdown"]):
        notes.append("PASS selection metrics == candidate.json metrics.")
    else:
        failures.append("Selection metrics %+.12g/%+.12g != candidate.json %+.12g/%+.12g" % (
            fin["total_return"], fin["max_drawdown"],
            candidate["metrics"]["total_return"], candidate["metrics"]["max_drawdown"]))

    print("\n[4] Notes")
    for n in notes:
        print("  * %s" % n)

    print("\n[5] Result")
    if failures:
        print("FAILURES (%d):" % len(failures))
        for f in failures:
            print("  - %s" % f)
        return 1
    print("All checks passed (no disagreement found).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

