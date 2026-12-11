"""Aggregate per-case or per-game results into summary numbers. No I/O here."""
import math
import statistics


def wilson_interval(wins: float, n: int, z: float = 1.96):
    """95% Wilson score interval for a win rate. Draws count as half a win."""
    if n == 0:
        return (0.0, 1.0)
    p = wins / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def summarize_cases(rows):
    """rows: dicts with status ('ok'|'invalid'|'timeout'|'crash'), score, runtime_s."""
    ok = [r for r in rows if r["status"] == "ok"]
    scores = [r["score"] for r in ok]
    runtimes = [r["runtime_s"] for r in rows]
    return {
        "cases": len(rows),
        "ok": len(ok),
        "invalid": sum(r["status"] == "invalid" for r in rows),
        "timeout": sum(r["status"] == "timeout" for r in rows),
        "crash": sum(r["status"] == "crash" for r in rows),
        "score_mean": statistics.fmean(scores) if scores else None,
        "score_total": sum(scores),
        "runtime_mean_s": statistics.fmean(runtimes) if runtimes else None,
        "runtime_max_s": max(runtimes) if runtimes else None,
    }


def summarize_games(rows):
    """rows: dicts with result in {'win','loss','draw','error'} from the candidate's view."""
    n = len(rows)
    wins = sum(r["result"] == "win" for r in rows)
    draws = sum(r["result"] == "draw" for r in rows)
    points = wins + 0.5 * draws
    low, high = wilson_interval(points, n)
    return {
        "games": n,
        "wins": wins,
        "losses": sum(r["result"] == "loss" for r in rows),
        "draws": draws,
        "errors": sum(r["result"] == "error" for r in rows),
        "win_rate": points / n if n else None,
        "win_rate_ci95": [round(low, 4), round(high, 4)],
    }
