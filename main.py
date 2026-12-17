#!/usr/bin/env python3.13
"""Futoshiki batch solver.

Each cell keeps its possible values as a bitmask.  A worklist propagates
every removal: maintaining, for each row/column and value, the number of
cells that can still hold it turns hidden singles and dead values into
O(1) bookkeeping per removed bit.  A single value leaves its row and
column, and an inequality pushes the smaller cell below the larger cell's
maximum and the larger cell above the smaller one's minimum.  When
propagation stalls, branch on the cell with the fewest values left.
"""

import os

_MASKS = {}


def _masks(n):
    m = _MASKS.get(n)
    if m is None:
        lo = [0] * (1 << (n + 1))
        hi = [0] * (1 << (n + 1))
        for d in range(1, 1 << (n + 1)):
            lo[d] = ((d & -d) << 1) - 1
            hi[d] = ~((1 << (d.bit_length() - 1)) - 1)
        m = _MASKS[n] = (lo, hi)
    return m


def solve_puzzle(n, grid, ineqs):
    size = n * n
    full = (1 << (n + 1)) - 2

    dom = [full] * size
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << v

    peers = []
    for r in range(n):
        for c in range(n):
            p = []
            for j in range(n):
                if j != c:
                    p.append(r * n + j)
                if j != r:
                    p.append(j * n + c)
            peers.append(p)

    less = [[] for _ in range(size)]
    greater = [[] for _ in range(size)]
    for r1, c1, r2, c2 in ineqs:
        a = r1 * n + c1
        b = r2 * n + c2
        less[a].append(b)
        greater[b].append(a)

    row_of = [i // n for i in range(size)]
    col_of = [i % n for i in range(size)]
    minmask, maxmask = _masks(n)

    def propagate(dom, counts, queue, assign=None):
        head = 0
        pending = []
        pe = peers
        le = less
        gr = greater
        ro = row_of
        co = col_of

        def remove(idx, bits):
            cur = dom[idx]
            nb = cur & ~bits
            if nb == cur:
                return True
            if nb == 0:
                return False
            dom[idx] = nb
            queue.append(idx)
            r = ro[idx]
            c = co[idx]
            rn = r * n
            cn = size + c * n
            gone = cur ^ nb
            while gone:
                b = gone & -gone
                gone ^= b
                v = b.bit_length() - 1
                i = rn + v - 1
                cnt = counts[i] - 1
                counts[i] = cnt
                if cnt == 0:
                    return False
                if cnt == 1:
                    for j in range(n):
                        p = rn + j
                        if dom[p] & b:
                            pending.append((p, b))
                            break
                i = cn + v - 1
                cnt = counts[i] - 1
                counts[i] = cnt
                if cnt == 0:
                    return False
                if cnt == 1:
                    for j in range(n):
                        p = j * n + c
                        if dom[p] & b:
                            pending.append((p, b))
                            break
            return True

        if assign is not None:
            idx, val = assign
            if not remove(idx, dom[idx] & ~val):
                return False

        while True:
            while head < len(queue):
                c = queue[head]
                head += 1
                d = dom[c]
                if d & (d - 1) == 0:
                    for p in pe[c]:
                        if dom[p] & d:
                            if not remove(p, d):
                                return False
                for o in le[c]:
                    bits = dom[o] & minmask[d]
                    if bits:
                        if not remove(o, bits):
                            return False
                for o in gr[c]:
                    bits = dom[o] & maxmask[d]
                    if bits:
                        if not remove(o, bits):
                            return False
            if not pending:
                return True
            p, b = pending.pop()
            if not remove(p, dom[p] & ~b):
                return False

    def search(dom, counts):
        best = -1
        best_count = 99
        for i in range(size):
            d = dom[i]
            if d & (d - 1):
                cnt = d.bit_count()
                if cnt < best_count:
                    best_count = cnt
                    best = i
                    if cnt == 2:
                        break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            b = d & -d
            d ^= b
            nd = dom[:]
            nc = counts[:]
            if propagate(nd, nc, [], assign=(best, b)):
                res = search(nd, nc)
                if res is not None:
                    return res
        return None

    counts = [0] * (2 * size)
    for i in range(size):
        r, c = divmod(i, n)
        d = dom[i]
        while d:
            b = d & -d
            d ^= b
            v = b.bit_length() - 1
            counts[r * n + v - 1] += 1
            counts[size + c * n + v - 1] += 1
    if not propagate(dom, counts, list(range(size))):
        return None
    return search(dom, counts)


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in sorted(os.listdir(indir)) if f.endswith(".in"))
    with open(os.path.join(indir, name), "rb") as f:
        tokens = f.read().split()
    it = iter(tokens)
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it))
        k = int(next(it))
        grid = [int(next(it)) for _ in range(n * n)]
        ineqs = [
            (int(next(it)), int(next(it)), int(next(it)), int(next(it)))
            for _ in range(k)
        ]
        sol = solve_puzzle(n, grid, ineqs)
        if sol is None:
            raise RuntimeError("unsolvable puzzle")
        for r in range(n):
            out.append(" ".join(str(sol[r * n + c].bit_length() - 1) for c in range(n)))
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
