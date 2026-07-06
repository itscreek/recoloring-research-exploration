"""exp11: safe-pick peeling with randomized choice among safe candidates.

Peeling rule (the one the proof needs):
  - candidates: corridor visitors w with Dep(w) defined and Dep-minimal
    (no other visitor's Dep among Pi_bg-ancestors of Dep(w));
  - SAFE: anc(Dep(w)) strands no free pair (for each free pair {u,v} and each
    corridor cell, not both tokens left sitting on that cell: for saddle,
    both A in / D out; for M=1 additionally both T in / Dep out, and both
    A in / T out);
  - pick RANDOMLY among safe candidates (adversarial for the exchange lemma:
    if some safe pick could doom a Yes instance, random choice will hit it);
  - if no safe candidate exists while free edges remain -> output No
    (justified by the safe-pick-existence lemma).

Verdicts compared against brute_orient.  Also runs on the R_test family from
exp10 (deep-exit variants) and random single-short-spine polytrees.

Usage: exp11_safe_peeling.py [iters] [seed]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp04_saddle_search import graph_family, sample_coloring
from experiments.exp06_bg_completeness import random_short_spine_polytree
from experiments.exp10_handcrafted import R as R_TEST
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.recolor import Instance


class PeelStuck(Exception):
    pass


def safe_peel_solve(inst: Instance, spine, rng) -> bool:
    R = inst.R
    x, y = spine
    gamma = list(inst.alpha)
    beta = inst.beta
    guard = 0
    while True:
        guard += 1
        if guard > 10 * inst.n + 20:
            raise PeelStuck("guard")
        cur = Instance(inst.n, inst.edges, gamma, beta, R)
        oi = OrientInstance(cur)
        forced = {}
        free_pairs = []
        for k, c in enumerate(oi.conflicts):
            a, b = oi.usable(c)
            if not a and not b:
                return False
            if a != b:
                forced[k] = "u" if a else "v"
            else:
                free_pairs.append(c)
        if not oi.pi_acyclic_partial(forced):
            return False
        if not free_pairs:
            return True

        # corridor events per token (positions of x and y in remaining path)
        offset, tot, adj, indeg = oi._pi_graph(forced)
        radj = [[] for _ in range(tot)]
        for a in range(tot):
            for b2 in adj[a]:
                radj[b2].append(a)

        def anc(ev):
            Sa = {ev}
            st = [ev]
            while st:
                q = st.pop()
                for f in radj[q]:
                    if f not in Sa:
                        Sa.add(f)
                        st.append(f)
            return Sa

        evs = {}
        deps = {}
        for v in range(inst.n):
            P = oi.P[v]
            d = {}
            if x in P:
                px = P.index(x)
                if px >= 1:
                    d["A"] = offset[v] + px
                if px < len(P) - 1:
                    d["T"] = offset[v] + px + 1   # arrival at next cell
            if y in P and y != x:
                py = P.index(y)
                if py >= 1:
                    d["T"] = offset[v] + py
                if py < len(P) - 1:
                    d["Dep"] = offset[v] + py + 1
            elif y == x and x in P:
                px = P.index(x)
                if px < len(P) - 1:
                    d["Dep"] = offset[v] + px + 1
                d.pop("T", None)
            if d:
                evs[v] = d
                if "Dep" in d:
                    deps[v] = d["Dep"]
        if not deps:
            raise PeelStuck("free edges but no departures")

        def stranded(S, u, kin, kout):
            du, dv = evs.get(u, {}), None
            return (kin in du and du[kin] in S) and \
                   (kout not in du or du[kout] not in S)

        def is_safe(S):
            for (u, v, _i, _j, _m) in free_pairs:
                for kin, kout in (("A", "T"), ("T", "Dep")) if y != x \
                        else (("A", "Dep"),):
                    su = (kin in evs.get(u, {}) and evs[u][kin] in S and
                          (kout not in evs[u] or evs[u][kout] not in S))
                    sv = (kin in evs.get(v, {}) and evs[v][kin] in S and
                          (kout not in evs[v] or evs[v][kout] not in S))
                    if su and sv:
                        return False
            return True

        webs = {v: anc(dep) for v, dep in deps.items()}
        minimal = [v for v, S in webs.items()
                   if not any(deps[z] in S for z in deps if z != v)]
        safe = [v for v in minimal if is_safe(webs[v])]
        if not safe:
            return False        # by the safe-pick-existence lemma
        w = rng.choice(safe)
        S = webs[w]
        # fire S: verify properness by simulation in topo order
        pos = oi.topo_positions(forced)

        def decode(e):
            for v in range(inst.n):
                L = oi.L(v)
                if offset[v] + 1 <= e <= offset[v] + L:
                    return (v, e - offset[v])
            raise PeelStuck("decode")
        evlist = sorted((pos[decode(e)], decode(e)) for e in S)
        state = list(gamma)
        newpos = [0] * inst.n
        for _, (v, p) in evlist:
            col = oi.P[v][p]
            for u2 in cur.adj[v]:
                if state[u2] == col:
                    raise PeelStuck(f"IMPROPER {v}->{col} vs {u2}")
            state[v] = col
            newpos[v] = max(newpos[v], p)
        gamma = [oi.P[v][newpos[v]] for v in range(inst.n)]


def run_family(name, R, iters, rng, stats, bad):
    sp = spines(R)
    if len(sp) != 1:
        return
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
                pv = safe_peel_solve(inst, sp[0], rng)
                if pv != gt:
                    stats["VERDICT_MISMATCH"] += 1
                    bad.append((name, fam, edges, col, gt, pv, None))
            except PeelStuck as ex:
                stats["PEELSTUCK"] += 1
                bad.append((name, fam, edges, col, gt, None, str(ex)))


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 4242
    rng = random.Random(seed)
    stats = Counter()
    bad = []
    for i in [1, 2, 5, 6, 7, 8, 9]:
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        run_family(f"others_{i}", R, iters, rng, stats, bad)
        print(f"others_{i}: {dict(stats)}", flush=True)
    run_family("R_test", R_TEST, 3 * iters, rng, stats, bad)
    print(f"R_test: {dict(stats)}", flush=True)
    for t in range(6):
        R = random_short_spine_polytree(rng.randrange(8, 13), rng,
                                        want_saddle=(t % 2 == 0))
        if R is not None:
            run_family(f"rand{t}", R, max(2, iters // 2), rng, stats, bad)
    print("== TOTAL ==", dict(stats))
    for rec in bad[:12]:
        name, fam, edges, col, gt, pv, ex = rec
        print(f"-- FAIL {name}/{fam}: gt={gt} peel={pv} ex={ex}")
        print(f"   edges={edges}\n   alpha={col[0]}\n   beta ={col[1]}")


if __name__ == "__main__":
    main()
