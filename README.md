# set-cover-solver

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/bbll-cy/set-cover-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/bbll-cy/set-cover-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/bbll-cy/set-cover-solver/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/bbll-cy/set-cover-solver/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in Python 3.13 (standard library only), built for
two make.fun bounties with the same brief — one solver, two entries:

- [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) — $2.01
- [Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) — $2.01

## Problem

Read a batch of exact Set Cover instances and print, one integer per line,
the minimum number of subsets covering `{0..U-1}` (or `-1` if impossible).
`U <= 40`, `M <= 64`, `T <= 64` instances per batch.

## Run

```bash
python3 main.py < sample.txt        # stdin -> stdout (the brief's check)
```

On make.fun's graders each run reads `/input/<id>.in` and writes
`/output/<id>.out` (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override).

## Method

Branch and bound over int bitmasks (U <= 40 fits one Python int):

- preprocessing: drop empty/duplicate sets, drop dominated sets
  (`S_i ⊆ S_j`), force essential elements (covered by exactly one set),
  instant `-1` if the union misses an element, `1` if one set covers all;
- greedy set cover as the upper bound — if it meets the lower bound, the
  instance is done with no search;
- lower bound = max(greedy packing bound, `ceil(remaining / max cover)`);
  the packing bound counts uncovered elements no two of which share a
  set. The packing bound is checked first; the ceil bound is only
  computed when packing alone does not prune;
- branch on the uncovered element with the fewest covering sets (static
  order, precomputed once per instance), trying covering sets
  largest-new-coverage first;
- dominance memo: a remaining mask reached with at least as many sets
  used as before is pruned.

## Local results (this VM, incl. Python startup)

| pack | cases | time | reference |
|---|---|---|---|
| ex1-brief | 2 | 0.02 s | pass |
| ex2-edges | 40 | 0.36 s | pass |
| p1-practice | 62 | 0.42–0.76 s | pass |
| p2-large | 49 | 0.52–0.55 s | pass |

Also cross-checked against an independent branch-and-bound variant on
300 random instances and against brute force on 120 small instances —
all agree.
