#!/usr/bin/env python3
"""Exact 0/1 knapsack batch solver for make.fun's Knapsack Blitz.

Each case meets at least one bound: n*W small, n*total_value small,
n <= 30, or everything fits. Pick the method that is fast under the
bound the case actually meets:
  - everything fits      -> take all usable items
  - n <= 30              -> meet in the middle
  - n*W <= 2e6           -> DP over capacity
  - otherwise            -> DP over value (min weight per value)
Reads the only file in /input, writes answers to /output/<id>.out.
"""
import os
import sys
from bisect import bisect_right


def solve_case(items, W):
    # items: list of (weight, value), already filtered to weight <= W, value > 0
    if not items or W == 0:
        return 0
    total_w = sum(w for w, _ in items)
    if total_w <= W:
        return sum(v for _, v in items)
    n = len(items)
    if n <= 30:
        return meet_in_middle(items, W)
    if n * W <= 2_000_000:
        return dp_capacity(items, W)
    return dp_value(items, W)


def meet_in_middle(items, W):
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(sw + w, sv + v) for sw, sv in out if sw + w <= W]
        return out

    # Pareto frontier of the right half: weight ascending, value strictly rising
    frontier = []
    best = -1
    for w, v in sorted(subsets(right)):
        if v > best:
            frontier.append((w, v))
            best = v
    weights = [w for w, _ in frontier]
    ans = 0
    for w, v in subsets(left):
        i = bisect_right(weights, W - w) - 1
        cand = v + (frontier[i][1] if i >= 0 else 0)
        if cand > ans:
            ans = cand
    return ans


def dp_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        row = dp
        for c in range(W, w - 1, -1):
            cand = row[c - w] + v
            if cand > row[c]:
                row[c] = cand
    return dp[W]


def dp_value(items, W):
    total_v = sum(v for _, v in items)
    INF = float("inf")
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    cur_max = 0
    for w, v in items:
        for val in range(cur_max, -1, -1):
            if dp[val] + w < dp[val + v]:
                dp[val + v] = dp[val] + w
        cur_max += v
    ans = 0
    for val in range(total_v + 1):
        if dp[val] <= W and val > ans:
            ans = val
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if not names:
        names = os.listdir(in_dir)
    name = sorted(names)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = list(map(int, fh.read().split()))
    it = iter(data)
    t = next(it, 0)
    answers = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = []
        for _ in range(n):
            w = next(it)
            v = next(it)
            if w <= W and v > 0:
                items.append((w, v))
        answers.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    sys.exit(main())
