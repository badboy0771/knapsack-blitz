# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/badboy0771/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/badboy0771/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in Python 3.13, standard library only.
It reads a batch from `/input/<id>.in` and writes one maximum value per
case to `/output/<id>.out` (stdin is closed, stdout is not read).

## Algorithm

Per case, after dropping items with weight > W and value 0:

- total usable weight ≤ W → answer is the total usable value;
- n × W ≤ 2,000,000 → DP over capacity (list-comprehension update);
- n × total usable value ≤ 2,000,000 → DP over value (min weight per value);
- n ≤ 30 → meet in the middle, both halves pruned to their Pareto
  frontier after every item, binary search for the best complement;
- otherwise → Pareto-frontier DP (safety net; the rules guarantee
  every hidden case meets one of the bounds above).

Input is parsed in one pass (`bytes.split()` + `map(int, ...)`), answers
are written in one write. No network, no other files, deterministic:
two runs write identical bytes.

## Test locally

```sh
mkdir -p /tmp/kb/input /tmp/kb/output
cp <kit>/examples/input/ex1-brief.in /tmp/kb/input/
KNAPSACK_INPUT_DIR=/tmp/kb/input KNAPSACK_OUTPUT_DIR=/tmp/kb/output \
  python3 main.py
diff /tmp/kb/output/ex1-brief.out <kit>/examples/reference/ex1-brief.out
```

All 4 public examples pass; 550 random small cases match brute force /
an independent sparse DP with 0 mismatches. Largest benchmarks on this
machine: N=20,000 W=60 in 0.11s, N=150 W=8000 in 0.10s, 3× MITM n=30
in 0.03s, 40-case mixed batch in 0.05s (caps are 1.5–1.6s).
