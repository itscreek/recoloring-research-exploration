"""exp09: the PEELING algorithm = the sufficiency proof, operationalized.

For a single-short-spine R (corridor [x,y], M<=1), decides an instance by:
  loop:
    0. residual conflict classification: dead -> No; Pi_bg cyclic -> No;
       no free edge -> Yes (Reformulation base case).
    1. w* := the corridor-visitor (token whose remaining path contains y and
       continues past it, i.e. has a corridor-departure event Dep(w*) =
       (w*, pos(y)+1)) minimizing tau(Dep(w*)) in a fixed topo order of Pi_bg.
       [If no such visitor but free edges exist -> assert False]
    2. S := ancestors of Dep(w*) in Pi_bg, plus Dep(w*).
       ASSERT P1: S contains no Dep(z) of any other visitor z.
       ASSERT P2: no free pair {u,v} has corridor-arrival events of both u,v
                  in S while the corresponding departures are not.
                  (would be a c-collision)
    3. fire S in tau order, simulating actual moves; ASSERT P3: every move is
       proper (no adjacent token on the target colour).
    4. gamma <- new positions; recurse on the residual instance.
Ground truth: brute_orient.  Any assertion failure or verdict mismatch is a
proof-gap witness and is dumped in full.

Usage: exp09_peeling.py [iters] [seed] [Rlist]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp04_saddle_search import graph_family, sample_coloring
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.recolor import Instance


class PeelFail(Exception):
    pass


def peel_solve(inst: Instance, spine, trace=False):
    """Returns True/False; raises PeelFail on assertion violations."""
    R = inst.R
    x, y = spine
    gamma = list(inst.alpha)
    beta = inst.beta
    guard = 0
    while True:
        guard += 1
        if guard > 10 * inst.n + 20:
            raise PeelFail("guard: too many peels")
        cur = Instance(inst.n, inst.edges, gamma, beta, R)
        oi = OrientInstance(cur)
        assert oi.pr_ok
        forced = {}
        free_pairs = []
        for k, c in enumerate(oi.conflicts):
            a, b = oi.usable(c)
            if not a and not b:
                return False
            if a != b:
                forced[k] = "u" if a else "v"
            else:
                free_pairs.append(k)
        if not oi.pi_acyclic_partial(forced):
            return False
        if not free_pairs:
            return True
        # ---- corridor-visitor departures ----
        # Dep(v) = (v, pos_v(y)+1) for tokens whose remaining path contains y
        # strictly interior (continues past y).
        deps = {}
        for v in range(inst.n):
            P = oi.P[v]
            if y in P:
                p = P.index(y)
                if p < len(P) - 1:
                    deps[v] = p + 1
        if not deps:
            raise PeelFail("free edges but no corridor departures")
        pos = oi.topo_positions(forced)
        w = min(deps, key=lambda v: pos[(v, deps[v])])
        # ---- ancestors of Dep(w) in Pi_bg ----
        offset, tot, adj, indeg = oi._pi_graph(forced)
        radj = [[] for _ in range(tot)]
        for a in range(tot):
            for b2 in adj[a]:
                radj[b2].append(a)
        target = offset[w] + deps[w]
        S = {target}
        stack = [target]
        while stack:
            e = stack.pop()
            for f in radj[e]:
                if f not in S:
                    S.add(f)
                    stack.append(f)
        # decode S into per-token max fired position
        newpos = [0] * inst.n
        for v in range(inst.n):
            L = oi.L(v)
            mx = 0
            for p in range(1, L + 1):
                if offset[v] + p in S:
                    if p != mx + 1:
                        raise PeelFail(f"S not chain-closed at token {v}")
                    mx = p
            newpos[v] = mx
        # P1: no other visitor's departure in S
        for v, dp in deps.items():
            if v != w and offset[v] + dp in S:
                raise PeelFail(f"P1: departure of {v} in S (w*={w})")
        # P2/P3: simulate firing S in tau (topo) order; check properness
        def decode(e):
            for v in range(inst.n):
                L = oi.L(v)
                if offset[v] + 1 <= e <= offset[v] + L:
                    return (v, e - offset[v])
            raise PeelFail("decode")
        evs = sorted((pos[decode(e)], decode(e)) for e in S)
        state = list(gamma)
        for _, (v, p) in evs:
            col = oi.P[v][p]
            for u2 in cur.adj[v]:
                if state[u2] == col:
                    raise PeelFail(f"P3: improper move {v}->{col} vs {u2}")
            state[v] = col
        gamma = [oi.P[v][newpos[v]] for v in range(inst.n)]
        if trace:
            print("  peeled", w, "->", gamma)


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 13
    rlist = ([int(t) for t in sys.argv[3].split(",")]
             if len(sys.argv) > 3 else [1, 2, 5, 6, 7, 8, 9])
    rng = random.Random(seed)
    stats = Counter()
    bad = []
    for i in rlist:
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        sp = spines(R)
        if len(sp) != 1:
            continue
        for it in range(iters):
            for fam, n, edges in graph_family(rng):
                col = sample_coloring(R, sp[0][0], n, edges, rng,
                                      p_cross=rng.choice([0.5, 0.7, 0.85]),
                                      p_plug=rng.choice([0.1, 0.25]))
                if col is None:
                    continue
                inst = Instance(n, edges, col[0], col[1], R)
                oi = OrientInstance(inst)
                nfree = sum(1 for cc in oi.conflicts
                            if oi.usable(cc) == (True, True))
                if nfree > 12:
                    continue
                gt = brute_orient(inst)
                stats["n"] += 1
                try:
                    pv = peel_solve(inst, sp[0])
                    if pv != gt:
                        stats["VERDICT_MISMATCH"] += 1
                        bad.append((i, fam, edges, col, gt, pv, None))
                except PeelFail as ex:
                    stats["PEELFAIL"] += 1
                    bad.append((i, fam, edges, col, gt, None, str(ex)))
        print(f"others_{i} done: {dict(stats)}", flush=True)
    print("== TOTAL ==", dict(stats))
    for rec in bad[:15]:
        i, fam, edges, col, gt, pv, ex = rec
        print(f"-- FAIL others_{i}/{fam}: gt={gt} peel={pv} ex={ex}")
        print(f"   edges={edges}")
        print(f"   alpha={col[0]}")
        print(f"   beta ={col[1]}")


if __name__ == "__main__":
    main()
