"""Evaluate an agent on a competition and write results/<competition>/<run_id>/.

Usage:
  python harness/evaluate.py <competition> --agent <agent_dir> --label <label> [--opponent <agent_dir>]
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import integrity  # noqa: E402
import metrics  # noqa: E402
import run  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True).stdout.strip() or "none"
    except OSError:
        return "none"

def uncommitted_evaluator_files():
    """Protected files or the manifest with changes not committed to git."""
    paths = [p.relative_to(ROOT).as_posix() for p in integrity.protected_files()]
    paths.append("harness/manifest.json")
    proc = subprocess.run(["git", "status", "--porcelain", "--"] + paths,
                          cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        return ["git status failed: " + proc.stderr.strip()]
    return proc.stdout.splitlines()

def build(cfg, agent_dir: Path):
    if cfg.get("build_cmd"):
        cmd = run.fill(cfg["build_cmd"], agent=agent_dir.as_posix())
        proc = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
        if proc.returncode != 0:
            sys.exit(f"Build failed:\n{proc.stderr[-3000:]}")


def evaluate_cases(cfg, comp_dir, agent_dir, out_dir):
    cases = sorted((comp_dir / "test-cases").glob("*.in"))
    rows = []
    for case in cases:
        out_file = out_dir / "outputs" / (case.stem + ".out")
        cmd = run.fill(cfg["agent_cmd"], agent=agent_dir.as_posix())
        status, runtime, err = run.run_case(cmd, case, out_file, cfg["time_limit_s"], ROOT)
        score, note = None, err
        if status == "ok":
            status, score, note = run.score_case(comp_dir / "scorer.py", case, out_file, ROOT)
        rows.append({"case": case.name, "status": status, "score": score,
                     "runtime_s": round(runtime, 4), "note": note[-300:]})
        print(f"{case.name}: {status} score={score} t={runtime:.2f}s")
    return rows, metrics.summarize_cases(rows)


def evaluate_games(cfg, agent_dir, opponent_dir, out_dir):
    cand = run.fill(cfg["agent_cmd"], agent=agent_dir.as_posix())
    opp = run.fill(cfg["agent_cmd"], agent=opponent_dir.as_posix())

    def one_game(i):
        seed = cfg.get("seed_start", 1) + i // 2      # each seed played twice, sides swapped
        cand_is_p1 = i % 2 == 0
        p1, p2 = (cand, opp) if cand_is_p1 else (opp, cand)
        log = out_dir / "logs" / f"game_{i:04d}.log"
        winner = run.play_match(cfg["match_cmd"], p1, p2, seed, ROOT, log, cfg.get("match_timeout_s", 120))
        if winner is None:
            result = "error"
        elif winner == 0:
            result = "draw"
        else:
            result = "win" if (winner == 1) == cand_is_p1 else "loss"
        return {"game": i, "seed": seed, "candidate_side": 1 if cand_is_p1 else 2, "result": result}

    with ThreadPoolExecutor(max_workers=cfg.get("parallel_games", 2)) as pool:
        rows = list(pool.map(one_game, range(cfg["games"])))
    return rows, metrics.summarize_games(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("competition")
    ap.add_argument("--agent", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--opponent", help="agent dir of the opponent (versus competitions)")
    args = ap.parse_args()

    problems = integrity.verify()
    if problems:
        sys.exit("Evaluator integrity check FAILED, refusing to run:\n  " + "\n  ".join(problems))

    dirty = uncommitted_evaluator_files()
    if dirty:
        sys.exit("Evaluator files have uncommitted changes, refusing to run:\n  " + "\n  ".join(dirty))

    comp_dir = ROOT / "competitions" / args.competition
    cfg = json.loads((comp_dir / "config.json").read_text())
    agent_dir = Path(args.agent).resolve()
    run_id = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "_" + args.label
    out_dir = ROOT / "results" / args.competition / run_id
    (out_dir / "outputs").mkdir(parents=True)
    (out_dir / "logs").mkdir()

    build(cfg, agent_dir)
    if cfg["type"] == "versus":
        if not args.opponent:
            sys.exit("--opponent is required for versus competitions")
        opponent_dir = Path(args.opponent).resolve()
        build(cfg, opponent_dir)
        rows, summary = evaluate_games(cfg, agent_dir, opponent_dir, out_dir)
    else:
        rows, summary = evaluate_cases(cfg, comp_dir, agent_dir, out_dir)

    summary.update({
        "run_id": run_id, "competition": args.competition, "type": cfg["type"],
        "objective": cfg.get("objective", "maximize"), "label": args.label,
        "agent": agent_dir.relative_to(ROOT).as_posix() if agent_dir.is_relative_to(ROOT) else str(agent_dir),
        "opponent": args.opponent, "git_commit": git_commit(),
        "evaluator_manifest": integrity.manifest_hash(),
    })
    with open(out_dir / "results.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(f"\nRun saved to {out_dir.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
