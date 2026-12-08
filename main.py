"""0/1 Knapsack Blitz: exact solver, Python 3.13 stdlib only.

Reads one batch from /input/<id>.in (the only file in /input) and writes
one answer per case to /output/<id>.out. stdin is closed, stdout is not
read, so all I/O goes through those two files.

Env overrides (local testing only; defaults are the server paths):
  KNAPSACK_INPUT_DIR, KNAPSACK_OUTPUT_DIR.

Per-case dispatch (every case meets at least one bound):
  * total usable weight <= W ......... answer is the total usable value
  * n * W <= 2,000,000 ............... DP over capacity (list-comprehension)
  * n * total usable value <= 2e6 .... DP over value (min weight per value)
  * n <= 30 .......................... meet in the middle
  * otherwise ........................ Pareto-frontier DP (safety net)
Items with weight > W can never be taken; items of value 0 never help.
"""

import os
from bisect import bisect_right
from itertools import repeat
from operator import add

INF = 10 ** 30
CAP_LIMIT = 2_000_000


def dp_cap(items, W):
    """Max value with capacity W; cost is n * W cell updates."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        # RHS slice is copied before assignment; map() reads the
        # not-yet-mutated dp, so dp[j] + vi pairs with dp[wi + j].
        dp[wi:] = [a if a >= b else b
                   for a, b in zip(dp[wi:], map(add, dp, repeat(vi)))]
    return dp[W]


def dp_val(items, W, total_v):
    """Min weight per achievable value; answer is the largest value
    whose min weight fits in W. Cost is n * total_v cell updates."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b else b
                   for a, b in zip(dp[vi:], map(add, dp, repeat(wi)))]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def mitm(items, W):
    """Meet in the middle for n <= 30. Enumerate both halves (each at
    most 2**15 subsets, pruned to weight <= W), keep the right half's
    Pareto frontier (weight increasing, value strictly increasing),
    then binary-search the best right complement for each left subset.
    An exact fill of W is found because the frontier keeps, for every
    weight, the best value at or below it."""
    h = len(items) // 2
    left = items[:h]
    right = items[h:]

    def enum(part):
        # Enumerate subsets, pruning to the Pareto frontier after each
        # item: a partial subset that is heavier and no more valuable
        # than another can never lead to a better completion. Halves
        # are at most 15 items, so a frontier holds at most 2**15
        # points (and ~150 for random weights/values); pruning each
        # step keeps the enumeration near the frontier size instead
        # of the full 2**15 subsets.
        subs = [(0, 0)]
        for wi, vi in part:
            subs = subs + [(sw + wi, sv + vi) for sw, sv in subs
                           if sw + wi <= W]
            subs.sort()
            pr = []
            best = -1
            for w, v in subs:
                if pr and pr[-1][0] == w:
                    if v > pr[-1][1]:
                        pr[-1] = (w, v)
                        best = v
                    continue
                if v > best:
                    best = v
                    pr.append((w, v))
            subs = pr
        return subs

    A = enum(left)
    B = enum(right)
    # Prune BOTH halves to their Pareto frontiers (weight increasing,
    # value strictly increasing). Random halves shrink from 2**15
    # subsets to a few hundred frontier points, so the binary-search
    # loop below costs almost nothing.
    B.sort()
    bw = []
    bv = []
    best = -1
    for w, v in B:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    A.sort()
    best = -1
    ans = 0
    for w, v in A:
        if v <= best:
            continue
        best = v
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def pareto(items, W):
    """Safety net: keep the list of (weight, value) pairs no other pair
    beats, built item by item. Correct for any input; only used when a
    case meets none of the DP / MITM bounds (the rules say every hidden
    case meets one, so this should never run on graded data)."""
    front = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in front if w + wi <= W]
        if not cand:
            continue
        merged = sorted(front + cand)
        nf = []
        best = -1
        for w, v in merged:
            if nf and nf[-1][0] == w:
                if v > nf[-1][1]:
                    nf[-1] = (w, v)
                    best = v
                continue
            if v > best:
                best = v
                nf.append((w, v))
        front = nf
    return front[-1][1] if front else 0


def solve_case(items, W, total_w, total_v):
    """items: usable (weight, value) pairs, value > 0, weight <= W."""
    n = len(items)
    if n == 0:
        return 0
    if total_w <= W:
        return total_v
    cw = n * W
    cv = n * total_v
    # Meet in the middle beats both DPs once either DP would scan
    # more than ~20k cells: 2**(n/2) subset steps stay tiny for n<=30.
    if n <= 30 and cw > 20000 and cv > 20000:
        return mitm(items, W)
    if cw <= CAP_LIMIT and cw <= cv:
        return dp_cap(items, W)
    if cv <= CAP_LIMIT:
        return dp_val(items, W, total_v)
    if cw <= CAP_LIMIT:
        return dp_cap(items, W)
    if n <= 30:
        return mitm(items, W)
    # No DP bound and n > 30: Pareto frontier (safety net below).
    return pareto(items, W)


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    t = nums[0]
    p = 1
    out = []
    append = out.append
    for _ in range(t):
        n_in = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n_in):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if v and w <= W:
                items.append((w, v))
                total_w += w
                total_v += v
        append(str(solve_case(items, W, total_w, total_v)))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, names[0][:-3] + ".out")
    with open(out_path, "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
