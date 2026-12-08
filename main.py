#!/usr/bin/env python3
"""Exact 0/1 knapsack solver.

Reads one batch of knapsack cases and writes one maximum total value per
case.  The grader mounts the batch at /input/<id>.in and expects the
answers at /output/<id>.out; when /input does not exist (local runs) the
program reads stdin and writes stdout instead.

Input format: first line T, then per case a line "N W" followed by N lines
"weight value".  Every answer is the exact optimal integer value.

Method, chosen per case by estimated cost (only exact methods are used):
  * every usable item fits -> sum of values;
  * DP over capacities when n * W is small;
  * DP over values (min weight for a value) when n * total value is small;
  * meet in the middle when n <= 32 and both DPs are too big;
  * a sparse Pareto-frontier DP as a safety net if none of the above
    applies (the rules guarantee one of the first four does).
Only the Python standard library is used.  The program is deterministic:
the same input always produces byte-identical output.
"""

import os
import sys
from bisect import bisect_right
from itertools import accumulate

INF = 10 ** 30
# Hard guards so no method is ever started on a table it cannot hold.
_MAX_TABLE = 4_000_000


def solve_capacity(items, W):
    """DP over capacities. items: (weight, value), 0 < weight <= W, value > 0.

    dp[c] is the best value with capacity exactly c (at most c, since dp is
    non-decreasing).  Both slices are copies taken before the assignment,
    so each item is used at most once.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def solve_value(items, W):
    """DP over values. items: (weight, value), 0 < weight <= W, value > 0.

    dp[x] is the least weight reaching value exactly x.  Afterwards the
    suffix minima give, for every value, the least weight reaching at
    least that value; the answer is the largest value whose weight fits.
    """
    total_v = 0
    for _, v in items:
        total_v += v
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:total_v + 1 - v])]
    suf = list(accumulate(reversed(dp), min))[::-1]
    return bisect_right(suf, W) - 1


def _subsets(part, W):
    """All (weight, value) pairs of subsets of part with weight <= W."""
    res = [(0, 0)]
    for w, v in part:
        res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
    return res


def solve_mitm(items, W):
    """Meet in the middle. items: (weight, value), 0 < weight <= W, value > 0."""
    n = len(items)
    half = n // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_sparse(items, W):
    """Pareto-frontier DP: exact for any case, used only as a safety net.

    Keeps the list of (weight, value) pairs no other pair beats, sorted by
    weight with strictly increasing value.
    """
    frontier = [(0, 0)]
    for w, v in items:
        new = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged = sorted(frontier + new)
        pruned = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                pruned.append((fw, fv))
        frontier = pruned
    return frontier[-1][1]


def solve_case(raw_items, W):
    """Exact maximum total value for one case."""
    # Zero-weight, positive-value items are always free: take them all,
    # whatever W is (including W == 0). The methods below all assume w > 0.
    free_value = 0
    rest = []
    for w, v in raw_items:
        if w == 0 and v > 0:
            free_value += v
        elif w > 0 and v > 0 and w <= W:
            rest.append((w, v))
    if W <= 0 or not rest:
        return free_value
    usable = rest
    n = len(usable)
    if n == 0:
        return free_value
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return free_value + total_v

    cap_cost = None
    if W <= _MAX_TABLE:
        cap_cost = n * W
    val_cost = None
    if total_v <= _MAX_TABLE:
        val_cost = n * total_v
    mitm_cost = None
    if n <= 32:
        mitm_cost = 3 * ((1 << (n // 2)) + (1 << (n - n // 2)))

    best = None
    method = None
    for cost, name in ((cap_cost, "cap"), (val_cost, "val"),
                       (mitm_cost, "mitm")):
        if cost is not None and (best is None or cost < best):
            best = cost
            method = name
    if method == "cap":
        return free_value + solve_capacity(usable, W)
    if method == "val":
        return free_value + solve_value(usable, W)
    if method == "mitm":
        return free_value + solve_mitm(usable, W)
    return free_value + solve_sparse(usable, W)


def solve(data):
    """Solve a whole batch; data is the raw input bytes. Returns output bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, W)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = [nm for nm in os.listdir(in_dir) if nm.endswith(".in")]
        if not names:
            names = os.listdir(in_dir)
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join(out_dir, out_name), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
