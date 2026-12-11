"""Compare a candidate run with a baseline run and print a decision.

Optimization / puzzle runs (two run dirs, same competition, same test cases):
  python harness/compare.py results/<comp>/<baseline_run> results/<comp>/<candidate_run> --hypothesis "..."
Versus runs (one run dir: candidate already played the baseline):
  python harness/compare.py results/<comp>/<candidate_run> --hypothesis "..."

Add --record to append the outcome to experiments/experiments.csv.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "experiments" / "experiments.csv"
FIELDS = ["date", "competition", "hypothesis", "baseline_run", "candidate_run",
          "baseline_metric", "candidate_metric", "decision", "reasons"]
FAIL_STATUSES = {"invalid", "timeout", "crash"}


def load(run_dir: Path):
    summary = json.loads((run_dir / "summary.json").read_text())
    rows = [json.loads(line) for line in (run_dir / "results.jsonl").read_text().splitlines() if line]
    return summary, rows


def compare_cases(base_dir: Path, cand_dir: Path, min_rel_delta: float):
    bs, brows = load(base_dir)
    cs, crows = load(cand_dir)
    reasons = []
    if bs["competition"] != cs["competition"]:
        sys.exit("Runs are from different competitions.")
    if bs["evaluator_manifest"] != cs["evaluator_manifest"]:
        sys.exit("Runs used different evaluator versions: re-run the baseline first.")
    b = {r["case"]: r for r in brows}
    c = {r["case"]: r for r in crows}
    if b.keys() != c.keys():
        sys.exit("Runs used different test cases.")
    sign = 1 if bs["objective"] == "maximize" else -1
    better = worse = equal = 0
    new_failures = []
    for case in sorted(b):
        bf, cf = b[case]["status"] in FAIL_STATUSES, c[case]["status"] in FAIL_STATUSES
        if cf and not bf:
            new_failures.append(case)
            worse += 1
        elif bf and not cf:
            better += 1
        elif bf and cf:
            equal += 1
        else:
            d = sign * (c[case]["score"] - b[case]["score"])
            better += d > 1e-12
            worse += d < -1e-12
            equal += abs(d) <= 1e-12
    bm, cm = bs["score_mean"] or 0.0, cs["score_mean"] or 0.0
    rel = sign * (cm - bm) / abs(bm) if bm else 0.0
    print(f"Cases: {len(b)}  better: {better}  worse: {worse}  equal: {equal}")
    print(f"Mean score: baseline {bm:.4f}  candidate {cm:.4f}  relative change {rel:+.2%}")
    print(f"Max runtime: baseline {bs['runtime_max_s']}s  candidate {cs['runtime_max_s']}s")
    if new_failures:
        reasons.append(f"new failures on {len(new_failures)} cases: {', '.join(new_failures[:10])}")
    if worse >= better:
        reasons.append(f"not better on more cases than worse ({better} vs {worse})")
    if rel <= min_rel_delta:
        reasons.append(f"mean improvement {rel:+.2%} is not above the {min_rel_delta:.2%} threshold")
    decision = "REJECT" if reasons else "ACCEPT"
    return bs, cs, f"{bm:.4f}", f"{cm:.4f}", decision, reasons


def compare_versus(run_dir: Path):
    s, _ = load(run_dir)
    low, high = s["win_rate_ci95"]
    print(f"Games: {s['games']}  W/L/D: {s['wins']}/{s['losses']}/{s['draws']}  errors: {s['errors']}")
    print(f"Win rate {s['win_rate']:.3f}  95% CI [{low:.3f}, {high:.3f}]")
    reasons = []
    if s["errors"]:
        reasons.append(f"{s['errors']} games ended in an error")
    if low <= 0.5:
        reasons.append("95% CI lower bound is not above 0.50: play more games or the change is not better")
    decision = "REJECT" if reasons else "ACCEPT"
    return s, s, "0.5000", f"{s['win_rate']:.4f}", decision, reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", help="baseline_run candidate_run, or one versus run")
    ap.add_argument("--hypothesis", default="")
    ap.add_argument("--min-rel-delta", type=float, default=0.0)
    ap.add_argument("--record", action="store_true")
    args = ap.parse_args()
    dirs = [Path(r).resolve() for r in args.runs]
    if len(dirs) == 2:
        bs, cs, bmet, cmet, decision, reasons = compare_cases(dirs[0], dirs[1], args.min_rel_delta)
    elif len(dirs) == 1:
        bs, cs, bmet, cmet, decision, reasons = compare_versus(dirs[0])
    else:
        sys.exit("Give two run dirs (cases) or one (versus).")
    print(f"\nDECISION: {decision}")
    for r in reasons:
        print(f"  - {r}")
    if args.record:
        new_file = not LOG.exists()
        with open(LOG, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new_file:
                w.writeheader()
            w.writerow({
                "date": dt.datetime.now().isoformat(timespec="seconds"),
                "competition": cs["competition"], "hypothesis": args.hypothesis,
                "baseline_run": bs["run_id"] if len(dirs) == 2 else (cs.get("opponent") or ""),
                "candidate_run": cs["run_id"], "baseline_metric": bmet, "candidate_metric": cmet,
                "decision": decision, "reasons": "; ".join(reasons),
            })
        print(f"Recorded in {LOG.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
