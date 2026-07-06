"""exp07: EXHAUSTIVE bg-completeness verification on small graphs.

For a given R, enumerate ALL instances (G, alpha, beta) where G is a fixed
small graph and every vertex gets an arbitrary R-path (alpha(v), beta(v)) with
alpha(v) <=_R beta(v) — this is the full instance space with PR built in
(includes crossers, plugs, locals, unrelated tokens).  Properness filtering
per edge.  Dedup by graph automorphisms.  Verdict: solve_bg_only vs
brute_orient.

Per-pair caching makes this fast: for each ordered pair of paths, the
conflict record (dead / forced+arcs / free+two bundles) is precomputed.

Usage: exp07_exhaustive_small.py <dotfile|others_i> <graph> [sample_cap]
graph in {C4, C5, K4, P3, P4, theta}
"""
from __future__ import annotations

import random
import sys
from itertools import product

from tools.orient import diagonal, load_dot
from tools.recolor import Recolorability

GRAPHS = {
    "P3": (3, [(0, 1), (1, 2)], [[0, 1, 2], [2, 1, 0]]),
    "P4": (4, [(0, 1), (1, 2), (2, 3)], [[0, 1, 2, 3], [3, 2, 1, 0]]),
    "C4": (4, [(0, 1), (1, 2), (2, 3), (3, 0)], None),  # dihedral, computed
    "C5": (5, [(i, (i + 1) % 5) for i in range(5)], None),
    "K4": (4, [(a, b) for a in range(4) for b in range(a + 1, 4)], None),
    "theta": (6, [(0, 1), (1, 2), (0, 3), (3, 2), (0, 4), (4, 5), (5, 2)],
              [list(range(6)), [2, 1, 0, 3, 5, 4]]),
}


def graph_autos(n, edges):
    es = {(min(a, b), max(a, b)) for a, b in edges}
    autos = []
    import itertools
    for perm in itertools.permutations(range(n)):
        if {(min(perm[a], perm[b]), max(perm[a], perm[b])) for a, b in es} == es:
            autos.append(list(perm))
    return autos


class PairCache:
    """conflict record per ordered pair of path-indices."""

    def __init__(self, R: Recolorability):
        self.R = R
        self.paths = []
        for a in range(R.k):
            for b in range(R.k):
                if R.reachable(a, b):
                    self.paths.append(tuple(R.path(a, b)))
        self.np = len(self.paths)
        self.rec = {}
        for x in range(self.np):
            for y in range(x, self.np):
                Pu, Pv = self.paths[x], self.paths[y]
                if Pu[0] == Pv[0] or Pu[-1] == Pv[-1]:
                    self.rec[(x, y)] = ("improper",)
                    continue
                d = diagonal(Pu, Pv)
                if d is None:
                    self.rec[(x, y)] = ("none",)
                    continue
                i, j, m = d
                Lu, Lv = len(Pu) - 1, len(Pv) - 1
                ul = (i + m < Lu) and (j >= 1)
                vl = (j + m < Lv) and (i >= 1)
                bu = tuple(((0, i + t + 1), (1, j + t)) for t in range(m + 1))
                bv = tuple(((1, j + t + 1), (0, i + t)) for t in range(m + 1))
                if not ul and not vl:
                    self.rec[(x, y)] = ("dead",)
                elif ul and vl:
                    self.rec[(x, y)] = ("free", bu, bv)
                else:
                    self.rec[(x, y)] = ("forced", bu if ul else bv)

    def get(self, x, y):
        """record with roles resolved: returns (kind, ...bundles with side
        0 meaning x's token, 1 meaning y's)."""
        if x <= y:
            return self.rec[(x, y)]
        r = self.rec[(y, x)]
        if r[0] in ("improper", "none", "dead"):
            return r
        swap = lambda b: tuple(((1 - s1, p1), (1 - s2, p2))
                               for ((s1, p1), (s2, p2)) in b)
        if r[0] == "free":
            return ("free", swap(r[1]), swap(r[2]))
        return ("forced", swap(r[1]))


def check_assignment(pc: PairCache, n, edges, assign):
    """Returns (bg_verdict, brute_verdict) or None if improper."""
    rs = []
    for (u, v) in edges:
        r = pc.get(assign[u], assign[v])
        if r[0] == "improper":
            return None
        rs.append(((u, v), r))
    recs = []
    free = []
    for (uv, r) in rs:
        if r[0] == "dead":
            return (False, False)
        if r[0] == "none":
            continue
        if r[0] == "forced":
            recs.append((uv, r[1]))
        else:
            free.append((uv, r[1], r[2]))
    # milestone ids
    offset = []
    tot = 0
    for v in range(n):
        offset.append(tot - 1)
        tot += len(pc.paths[assign[v]]) - 1
    base = []
    for v in range(n):
        L = len(pc.paths[assign[v]]) - 1
        for p in range(1, L):
            base.append((offset[v] + p, offset[v] + p + 1))

    def mid(side_pos, uv):
        (s, p) = side_pos
        v = uv[s]
        return offset[v] + p

    def bundle_arcs(uv, b):
        return [(mid(a, uv), mid(bb, uv)) for a, bb in b]

    forced_arcs = []
    for uv, b in recs:
        forced_arcs.extend(bundle_arcs(uv, b))

    def acyclic(extra):
        adj = [[] for _ in range(tot)]
        indeg = [0] * tot
        for a, b in base:
            adj[a].append(b)
            indeg[b] += 1
        for a, b in forced_arcs:
            adj[a].append(b)
            indeg[b] += 1
        for a, b in extra:
            adj[a].append(b)
            indeg[b] += 1
        stack = [x for x in range(tot) if indeg[x] == 0]
        seen = 0
        while stack:
            x = stack.pop()
            seen += 1
            for y in adj[x]:
                indeg[y] -= 1
                if indeg[y] == 0:
                    stack.append(y)
        return seen == tot

    bg = acyclic([])
    if not free:
        return (bg, bg)
    if not bg:
        return (bg, False)   # brute adds arcs only: still cyclic
    brute = False
    for combo in product(range(2), repeat=len(free)):
        extra = []
        for (uv, bu, bv), ch in zip(free, combo):
            extra.extend(bundle_arcs(uv, bu if ch == 0 else bv))
        if acyclic(extra):
            brute = True
            break
    return (bg, brute)


def main():
    tag = sys.argv[1]
    gname = sys.argv[2]
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    path = (f"data/n11_none/others/others_{tag}.dot"
            if tag.isdigit() else tag)
    R = load_dot(path)
    pc = PairCache(R)
    n, edges, autos = GRAPHS[gname][0], GRAPHS[gname][1], GRAPHS[gname][2]
    if autos is None:
        autos = graph_autos(n, edges)
    print(f"R={tag} k={R.k} paths={pc.np} G={gname} autos={len(autos)}",
          flush=True)
    rng = random.Random(99)
    total = mism = yes = 0
    bad = []
    if cap:
        it = (tuple(rng.randrange(pc.np) for _ in range(n))
              for _ in range(cap))
    else:
        it = product(range(pc.np), repeat=n)
    for assign in it:
        # canonical under automorphisms
        if not cap:
            can = min(tuple(assign[a.index(v)] for v in range(n))
                      for a in autos)
            if tuple(assign) != can:
                continue
        res = check_assignment(pc, n, edges, assign)
        if res is None:
            continue
        bg, brute = res
        total += 1
        yes += brute
        if bg != brute:
            mism += 1
            if len(bad) < 10:
                bad.append((assign, bg, brute))
    print(f"total={total} yes={yes} MISMATCHES={mism}")
    for assign, bg, brute in bad:
        print("  BAD", [pc.paths[i] for i in assign], "bg=", bg, "brute=", brute)


if __name__ == "__main__":
    main()
