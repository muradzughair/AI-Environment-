"""PreToolUse hook: block any tool call that would change the evaluator.

Exit code 2 blocks the call and shows stderr to Claude. Exit 0 lets it continue.
"""
import json
import re
import sys

PROTECTED = [
    r"(^|[^\w.-])harness[\\/]",
    r"(^|[^\w.-])competitions[\\/][^\\/]+[\\/](scorer\.py|config\.json|test-cases|referee)",
    r"(^|[^\w.-])experiments[\\/]experiments\.csv",
    r"(^|[^\w.-])\.claude[\\/](settings(\.local)?\.json|hooks)",
]
WRITE_WORDS = r"(>>?\s*['\"]?[^\s|;&]*(harness|experiments|competitions|\.claude)|\bset-content\b|\badd-content\b|\bout-file\b|\bremove-item\b|\bmove-item\b|\bcopy-item\b|" \
              r"\brm\b|\bmv\b|\bcp\b|\bdel\b|\bsed\b|\btee\b|\bgit\s+(checkout|restore|reset|rm|mv)\b|" \
              r"\bopen\(|\bwrite_text\b|\bwrite\(|\bintegrity\.py\s+lock\b)"


def touches_protected(text: str) -> bool:
    text = text.replace("\\\\", "\\")
    return any(re.search(p, text, re.IGNORECASE) for p in PROTECTED)


def main():
    call = json.load(sys.stdin)
    tool = call.get("tool_name", "")
    args = call.get("tool_input", {})
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = args.get("file_path") or args.get("notebook_path") or ""
        if touches_protected(path):
            print(f"Blocked: {path} is part of the evaluator. Change the agent, not the measurement.",
                  file=sys.stderr)
            sys.exit(2)
    if tool in ("Bash", "PowerShell"):
        cmd = args.get("command", "")
        if re.search(r"integrity\.py\s+lock", cmd, re.IGNORECASE) or (
                touches_protected(cmd) and re.search(WRITE_WORDS, cmd, re.IGNORECASE)):
            print("Blocked: this command could modify the evaluator or the experiment log. "
                  "Only harness/evaluate.py and harness/compare.py --record may write results.",
                  file=sys.stderr)
            sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
