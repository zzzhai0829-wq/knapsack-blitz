# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zzzhai0829-wq/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zzzhai0829-wq/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on make.fun.

An exact 0/1 knapsack solver in Python 3.13, standard library only. It reads a
batch of cases and writes the exact maximum total value for each one. Scoring
is by least CPU time among entries that pass every hidden case, so the solver
picks the cheapest exact method per case instead of one method for all.

## Run it

```sh
python3 main.py < input.in > output.out
```

On the grader the batch is read from `/input/<id>.in` and the answers are
written to `/output/<id>.out` (stdin is closed there); locally, without
`/input`, the program reads stdin and writes stdout.

Input format: first line `T`, then per case a line `N W` followed by `N`
lines `weight value`. Output: one line per case, the maximum total value.

## How it solves

Per case, after dropping items heavier than `W` and items worth 0:

- every usable item fits in `W` → the answer is the sum of their values;
- otherwise the cheapest exact method wins, by estimated cell count:
  - **DP over capacities** when `n * W` is small (a tight list-comprehension
    update, one pass per item, no per-cell Python loop);
  - **DP over values** (least weight for each value, then a suffix-minimum
    scan) when `n * total value` is small;
  - **meet in the middle** when `n <= 32` and both DPs are too big;
  - a sparse Pareto-frontier DP as a safety net if none of the above applies.

Every method is exact — no heuristics, no approximations. The program is
deterministic: the same input always produces byte-identical output.

## Tests

- All 4 public examples pass byte-for-byte against `examples/reference/`.
- 400 random small cases checked against brute-force enumeration, with each
  of the four methods forced in turn where it applies.
- 120 medium random cases cross-checked between the methods and an
  independent Pareto-frontier implementation.
- Hidden-test-shaped stress cases (1,500 small cases; 3 × 15,000 all-fit
  cases; N = 20,000 with W = 4,000 and with W = 60; 40 mixed cases;
  meet-in-the-middle cases of n = 26/28/30; N = 150 with W = 8,000;
  20 practice-like cases; 2 × N = 500 small-value cases) all correct, each
  well inside its time cap on this machine.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
