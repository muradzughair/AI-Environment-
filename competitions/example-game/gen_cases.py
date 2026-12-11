"""Generate fixed knapsack test cases. Run once, by you, then lock the evaluator."""
import random
from pathlib import Path

out = Path(__file__).resolve().parent / "test-cases"
out.mkdir(exist_ok=True)
for i in range(20):
    rng = random.Random(1000 + i)
    n = rng.randint(10, 200)
    items = [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(n)]
    cap = sum(w for w, _ in items) // rng.choice([2, 3, 4])
    lines = [f"{n} {cap}"] + [f"{w} {v}" for w, v in items]
    (out / f"case_{i:02d}.in").write_text("\n".join(lines) + "\n")
print("wrote 20 cases to", out)
