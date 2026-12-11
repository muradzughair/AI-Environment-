"""Run one agent on one test case, or one versus match. Deterministic plumbing only."""
import json
import subprocess
import sys
import time
from pathlib import Path


def fill(template: str, **values) -> str:
    for key, val in values.items():
        template = template.replace("{" + key + "}", str(val))
    return template


def run_case(agent_cmd: str, case_file: Path, out_file: Path, time_limit_s: float, cwd: Path):
    """Feed the case on stdin, save stdout to out_file. Returns (status, runtime_s, stderr_tail)."""
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            agent_cmd, shell=True, cwd=cwd, input=case_file.read_text(),
            capture_output=True, text=True, timeout=time_limit_s,
        )
    except subprocess.TimeoutExpired:
        return "timeout", time.perf_counter() - start, ""
    runtime = time.perf_counter() - start
    out_file.write_text(proc.stdout)
    status = "ok" if proc.returncode == 0 else "crash"
    return status, runtime, proc.stderr[-2000:]


def score_case(scorer: Path, case_file: Path, out_file: Path, cwd: Path):
    """The official scorer prints one number, or INVALID <reason>, as its last line."""
    proc = subprocess.run(
        [sys.executable, str(scorer), str(case_file), str(out_file)],
        cwd=cwd, capture_output=True, text=True, timeout=120,
    )
    lines = proc.stdout.strip().splitlines()
    last = lines[-1] if lines else "INVALID scorer printed nothing"
    if last.startswith("INVALID"):
        return "invalid", None, last
    return "ok", float(last), ""


def play_match(match_cmd: str, p1: str, p2: str, seed: int, cwd: Path, log_file: Path, timeout_s: float):
    """match_cmd prints JSON like {"winner": 1} (0 = draw) as its last stdout line."""
    cmd = fill(match_cmd, p1=p1, p2=p2, seed=seed)
    try:
        proc = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        log_file.write_text("match timed out\n")
        return None
    log_file.write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr)
    try:
        return int(json.loads(proc.stdout.strip().splitlines()[-1])["winner"])
    except (ValueError, KeyError, IndexError):
        return None
