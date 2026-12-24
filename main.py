#!/usr/bin/env python3
"""Exact minimum set cover (make.fun: Set Cover Blitz / Exact Set Cover Benchmark).

Reads a batch of instances, writes the minimum number of subsets covering
{0..U-1} per instance, or -1 if impossible. Python 3.13 stdlib only.

Grader contract: read /input/<id>.in, write /output/<id>.out (env overrides
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR). Falls back to stdin -> stdout so the
brief's local check (`python3 main.py < sample.txt`) works too.

Method (branch and bound on int bitmasks, U <= 40 fits one Python int):
  * preprocessing: drop empty/duplicate sets, drop dominated sets
    (S_i subset of S_j), force essential elements (covered by exactly one
    set), immediate -1 if the union misses an element, 1 if one set
    covers everything;
  * greedy set cover gives an upper bound; if it meets the lower bound
    the instance is done with no search;
  * lower bound = max(greedy packing bound, ceil(remaining / max cover)):
    the packing bound counts uncovered elements no two of which share a
    set (each needs its own set). The packing bound is checked first and
    the ceil bound is only computed when the packing bound alone does not
    prune (it is the expensive one);
  * branch on the uncovered element with the fewest covering sets
    (static order, precomputed once per instance -- the same branching
    choices as a full dynamic scan on the public packs, at a fraction of
    the per-node cost), trying covering sets largest-new-coverage first;
  * dominance memo: a remaining mask reached with >= as many sets used
    as before is pruned.
"""
import os
import sys

sys.setrecursionlimit(10000)


def solve_instance(u, sets):
    full = (1 << u) - 1
    ss = sorted({s for s in sets if s}, key=lambda s: -s.bit_count())
    if not ss:
        return -1
    if any(s == full for s in ss):
        return 1
    union = 0
    for s in ss:
        union |= s
    if union != full:
        return -1
    # Dominated-set removal: S_i subset of S_j can never be needed.
    kept = []
    for s in ss:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    # Essential elements: an element covered by exactly one set forces it.
    forced = 0
    rem = full
    cur = kept
    while True:
        cur = sorted({s & rem for s in cur if s & rem},
                     key=lambda s: -s.bit_count())
        if not cur:
            return -1 if rem else forced
        cnt = {}
        for s in cur:
            m = s
            while m:
                b = m & -m
                cnt[b] = cnt.get(b, 0) + 1
                m ^= b
        ess = None
        for b, c in cnt.items():
            if c == 1:
                ess = b
                break
        if ess is None:
            break
        for s in cur:
            if s & ess:
                forced += 1
                rem &= ~s
                break
        if rem == 0:
            return forced
    kept2 = []
    for s in cur:
        if any(s | k == k for k in kept2):
            continue
        kept2.append(s)
    ans = _search(rem, kept2)
    if ans >= 1 << 29:  # unreachable in theory (union was checked); be safe
        return -1
    return forced + ans


def _search(rem, sets):
    if rem == 0:
        return 0
    S = sets
    cover = {}
    conflict = {}
    m = rem
    while m:
        b = m & -m
        cl = [i for i, s in enumerate(S) if s & b]
        cover[b] = cl
        c = 0
        for i in cl:
            c |= S[i]
        conflict[b] = c & rem
        m ^= b
    # Packing order: most constrained elements first.
    pack_order = sorted(cover,
                        key=lambda b: (len(cover[b]), -conflict[b].bit_count()))
    # Sets by decreasing size, for the ceil bound's early exit.
    order = sorted(range(len(S)), key=lambda i: -S[i].bit_count())
    sizes = [S[i].bit_count() for i in order]
    # Static branching order: elements with fewest covering sets first.
    static_min = sorted(cover, key=lambda b: len(cover[b]))

    def packing_lb(r):
        rr = r
        n = 0
        for b in pack_order:
            if rr & b:
                n += 1
                rr &= ~conflict[b]
                if not rr:
                    break
        return n

    def ceil_lb(r):
        best = 0
        pc = r.bit_count()
        for idx, i in enumerate(order):
            if sizes[idx] <= best:
                break
            c = (S[i] & r).bit_count()
            if c > best:
                best = c
                if best == pc:
                    break
        return 1 << 30 if best == 0 else -(-pc // best)

    # Greedy upper bound.
    r = rem
    ub = 0
    while r:
        bi, bc = -1, -1
        for i, s in enumerate(S):
            c = (s & r).bit_count()
            if c > bc:
                bc, bi = c, i
        if bc == 0:
            return 1 << 30
        r &= ~S[bi]
        ub += 1
    # Greedy already optimal: no search needed.
    a = packing_lb(rem)
    b = ceil_lb(rem)
    if ub == (a if a > b else b):
        return ub

    best = [ub]
    memo = {}

    def dfs(r, used):
        if r == 0:
            if used < best[0]:
                best[0] = used
            return
        # Packing bound first; ceil bound only if packing does not prune.
        if used + packing_lb(r) >= best[0]:
            return
        if used + ceil_lb(r) >= best[0]:
            return
        prev = memo.get(r)
        if prev is not None and prev <= used:
            return
        memo[r] = used
        for b in static_min:
            if r & b:
                cands = [i for i in cover[b] if S[i] & r]
                break
        for i in sorted(cands, key=lambda i: -(S[i] & r).bit_count()):
            dfs(r & ~S[i], used + 1)
            if used + 1 >= best[0]:
                break

    dfs(rem, 0)
    return best[0]


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            u = next(it)
            m = next(it)
        except StopIteration:
            break
        sets = []
        for _ in range(m):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_instance(u, sets)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        ins = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if ins:
            os.makedirs(out_dir, exist_ok=True)
            for name in ins:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    data = fh.read()
                ans = solve_batch(data)
                with open(os.path.join(out_dir, name[:-3] + ".out"),
                          "w", encoding="utf-8") as fh:
                    fh.write("\n".join(ans))
                    if ans:
                        fh.write("\n")
            return
    data = sys.stdin.buffer.read()
    ans = solve_batch(data)
    sys.stdout.write("\n".join(ans))
    if ans:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
