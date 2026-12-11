"""Hash the evaluation files so a run refuses to start if any of them changed.

Only a human runs `python harness/integrity.py lock` (Claude is denied this command).
evaluate.py calls verify() before every run.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "harness" / "manifest.json"
PROTECTED_IN_COMPETITION = ["config.json", "scorer.py", "test-cases", "referee"]


def protected_files():
    files = [p for p in (ROOT / "harness").glob("*.py")]
    for comp in sorted((ROOT / "competitions").glob("*")):
        for name in PROTECTED_IN_COMPETITION:
            target = comp / name
            if target.is_file():
                files.append(target)
            elif target.is_dir():
                files.extend(p for p in target.rglob("*") if p.is_file())
    return sorted(files)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("Refusing to lock: run this yourself in a real terminal.")
    if input("Type LOCK to sign the current evaluator files: ").strip() != "LOCK":
        sys.exit("Not locked.")
    data = {p.relative_to(ROOT).as_posix(): digest(p) for p in protected_files()}
    MANIFEST.write_text(json.dumps(data, indent=2, sort_keys=True))
    print(f"Locked {len(data)} evaluation files into {MANIFEST.relative_to(ROOT)}")


def verify():
    """Return a list of problems; empty means the evaluator is untouched."""
    if not MANIFEST.exists():
        return ["harness/manifest.json is missing: run `python harness/integrity.py lock` yourself"]
    locked = json.loads(MANIFEST.read_text())
    current = {p.relative_to(ROOT).as_posix(): digest(p) for p in protected_files()}
    problems = []
    for path, h in locked.items():
        if path not in current:
            problems.append(f"removed: {path}")
        elif current[path] != h:
            problems.append(f"changed: {path}")
    for path in current:
        if path not in locked:
            problems.append(f"new, not locked: {path}")
    return problems


def manifest_hash() -> str:
    return digest(MANIFEST)[:12] if MANIFEST.exists() else "none"


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
    else:
        issues = verify()
        print("OK: evaluator unchanged" if not issues else "\n".join(issues))
        sys.exit(1 if issues else 0)
