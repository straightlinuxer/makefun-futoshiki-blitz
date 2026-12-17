"""Futoshiki solver: fills each N by N grid with 1..N so every row and column holds each number
once, the givens stay and every inequality holds.

Each cell keeps its possible values as a bitmask. A work queue propagates three rules until nothing
changes: a cell with one value left takes it out of its row and column; a value that fits only one
cell of a row or column goes there; an inequality trims the smaller cell below the larger cell's
largest value and the larger cell above the smaller cell's smallest value. The search then branches
on the cell with the fewest values left, smallest value first, copying the masks.
"""

import os
import sys
from collections import deque


def solve(n, grid, ineq):
    nn = n * n
    full = (1 << n) - 1
    dom = [full] * nn
    for i in range(nn):
        if grid[i]:
            dom[i] = 1 << (grid[i] - 1)
    # neighbours inside a row or column, for the all-different rule
    peers = [[] for _ in range(nn)]
    for r in range(n):
        for c in range(n):
            i = r * n + c
            for cc in range(n):
                if cc != c:
                    peers[i].append(r * n + cc)
            for rr in range(n):
                if rr != r:
                    peers[i].append(rr * n + c)
    # inequalities per cell: (other, dir) with dir +1 when other > this
    ineqs = [[] for _ in range(nn)]
    for a, b in ineq:
        ineqs[a].append((b, 1))
        ineqs[b].append((a, -1))

    rows = [[r * n + c for c in range(n)] for r in range(n)]
    cols = [[r * n + c for r in range(n)] for c in range(n)]
    groups_all = rows + cols

    def low(m):
        return (m & -m).bit_length() - 1

    def high(m):
        return m.bit_length() - 1

    def propagate(dom):
        q = deque(range(nn))
        inq = [True] * nn
        while q:
            i = q.popleft()
            inq[i] = False
            m = dom[i]
            if m == 0:
                return False
            if m & (m - 1) == 0:
                for j in peers[i]:
                    if dom[j] & m:
                        dom[j] &= ~m
                        if dom[j] == 0:
                            return False
                        if not inq[j]:
                            inq[j] = True
                            q.append(j)
            for j, d in ineqs[i]:
                mj = dom[j]
                if d > 0:  # i < j: i stays below j's max, j stays above i's min
                    keep_i = (1 << (high(mj))) - 1 if mj else 0
                    if mj and (m & ~keep_i):
                        m &= keep_i
                        dom[i] = m
                        if m == 0:
                            return False
                    keep_j = ~((1 << (low(m) + 1)) - 1)
                    if mj & ~keep_j:
                        mj &= keep_j
                        if mj == 0:
                            return False
                        dom[j] = mj
                        if not inq[j]:
                            inq[j] = True
                            q.append(j)
                else:  # i > j
                    keep_i = ~((1 << (low(mj) + 1)) - 1) if mj else 0
                    if mj and (m & ~keep_i):
                        m &= keep_i
                        dom[i] = m
                        if m == 0:
                            return False
                    keep_j = (1 << (high(m))) - 1
                    if mj & ~keep_j:
                        mj &= keep_j
                        if mj == 0:
                            return False
                        dom[j] = mj
                        if not inq[j]:
                            inq[j] = True
                            q.append(j)
        # hidden singles: a value with one home in a row or column
        for group in groups_all:
            once = 0
            twice = 0
            for i in group:
                m = dom[i]
                twice |= once & m
                once |= m
            uniq = once & ~twice
            if uniq:
                for i in group:
                    m = dom[i]
                    hit = m & uniq
                    if hit:
                        if hit & (hit - 1) == 0:
                            dom[i] = hit
                            if not inq[i]:
                                inq[i] = True
                                q.append(i)
                        else:
                            dom[i] &= hit
                            if not inq[i]:
                                inq[i] = True
                                q.append(i)
        return True

    def search(dom):
        if not propagate(dom):
            return None
        best = -1
        bm = full + 1
        for i in range(nn):
            c = dom[i].bit_count()
            if c == 0:
                return None
            if c > 1 and c < bm:
                bm = c
                best = i
        if best < 0:
            return dom
        m = dom[best]
        while m:
            v = m & -m
            m ^= v
            nd = dom[:]
            nd[best] = v
            r = search(nd)
            if r is not None:
                return r
        return None

    res = search(dom)
    if res is None:
        return grid[:]
    out = [0] * nn
    for i in range(nn):
        m = res[i]
        out[i] = (m.bit_length() - 1) + 1 if m else 0
    return out


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = None
    for name in sorted(os.listdir(ind)):
        if name.endswith(".in"):
            src = name
            break
    if src is None:
        return
    with open(os.path.join(ind, src)) as fh:
        tok = fh.read().split()
    at = 0
    T = int(tok[at])
    at += 1
    out = []
    for _ in range(T):
        n = int(tok[at])
        k = int(tok[at + 1])
        at += 2
        grid = [int(tok[at + i]) for i in range(n * n)]
        at += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = (
                int(tok[at]),
                int(tok[at + 1]),
                int(tok[at + 2]),
                int(tok[at + 3]),
            )
            at += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, ineq)
        for r in range(n):
            out.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    os.makedirs(outd, exist_ok=True)
    with open(os.path.join(outd, src[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out))
        if out:
            fh.write("\n")


if __name__ == "__main__":
    main()
