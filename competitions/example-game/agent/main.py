"""Baseline agent: greedy by value/weight ratio."""
import sys

data = sys.stdin.read().split()
n, cap = int(data[0]), int(data[1])
items = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(n)]
order = sorted(range(n), key=lambda i: items[i][1] / items[i][0], reverse=True)
chosen, weight = [], 0
for i in order:
    if weight + items[i][0] <= cap:
        chosen.append(i)
        weight += items[i][0]
print(" ".join(map(str, chosen)))
