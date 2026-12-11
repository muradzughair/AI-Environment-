"""Official scorer: total value of chosen items, INVALID if over capacity or malformed."""
import sys

case_lines = open(sys.argv[1]).read().split("\n")
n, cap = map(int, case_lines[0].split())
items = [tuple(map(int, case_lines[1 + i].split())) for i in range(n)]
try:
    chosen = [int(x) for x in open(sys.argv[2]).read().split()]
except ValueError:
    print("INVALID output is not a list of integers")
    sys.exit()
if len(set(chosen)) != len(chosen) or any(not 0 <= i < n for i in chosen):
    print("INVALID duplicate or out-of-range index")
    sys.exit()
weight = sum(items[i][0] for i in chosen)
if weight > cap:
    print(f"INVALID weight {weight} exceeds capacity {cap}")
    sys.exit()
print(sum(items[i][1] for i in chosen))
