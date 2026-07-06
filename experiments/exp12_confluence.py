"""exp12: confluence of safe-pick peeling.

For each instance, explore the FULL peeling tree: at every level branch over
ALL safe Dep-minimal picks; record the set of verdicts reached.  Confluence
hypothesis: all branches agree (and agree with brute_orient) — i.e., no safe
pick can doom a Yes instance or rescue a No one.

Usage: exp12_confluence.py [iters] [seed] [cap]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp04_saddle_search import graph_family, sample_coloring
from experiments.exp10_handcrafted import R as R_TEST
from experiments.exp11_safe_peeling import PeelStuck
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.recolor import Instance


def all_picks_solve(inst, spine, cap=200):
    """Explore all safe picks; returns set of leaf verdicts (True/False),
    counting explored branches (capped)."""
    import experiments.exp11_safe_peeling as sp11
    R = inst.R
    x, y = spine
    results = set()
    count = [0]

    def rec(gamma, depth):
        if count[0] > cap or len(results) == 2:
            return
        cur = Instance(inst.n, inst.edges, gamma, inst.beta, R)
        oi = OrientInstance(cur)
        forced = {}
        free_pairs = []
        for k, c in enumerate(oi.conflicts):
            a, b = oi.usable(c)
            if not a and not b:
                results.add(False)
                count[0] += 1
                return
            if a != b:
                forced[k] = "u" if a else "v"
            else:
                free_pairs.append(c)
        if not oi.pi_acyclic_partial(forced):
            results.add(False)
            count[0] += 1
            return
        if not free_pairs:
            results.add(True)
            count[0] += 1
            return
        # replicate exp11 internals to enumerate safe picks
        offset, tot, adj, indeg = oi._pi_graph(forced)
        radj = [[] for _ in range(tot)]
        for a in range(tot):
            for b2 in adj[a]:
                radj[b2].append(a)

        def anc(ev):
            S = {ev}
            st = [ev]
            while st:
                q = st.pop()
                for f in radj[q]:
                    if f not in S:
                        S.add(f)
                        st.append(f)
            return S

        evs = {}
        deps = {}
        for v in range(inst.n):
            P = oi.P[v]
            d = {}
            if x in P:
                px = P.index(x)
                if px >= 1:
                    d["A"] = offset[v] + px
                if px < len(P) - 1 and y != x:
                    d["T"] = offset[v] + px + 1
            if y in P and y != x:
                py = P.index(y)
                if py < len(P) - 1:
                    d["Dep"] = offset[v] + py + 1
            elif y == x and x in P:
                px = P.index(x)
                if px < len(P) - 1:
                    d["Dep"] = offset[v] + px + 1
            if d:
                evs[v] = d
                if "Dep" in d:
                    deps[v] = d["Dep"]
        if not deps:
            results.add(False)
            count[0] += 1
            return
        webs = {v: anc(dep) for v, dep in deps.items()}
        minimal = [v for v, S in webs.items()
                   if not any(deps[z] in S for z in deps if z != v)]

        def is_safe(S):
            for (u, v, _i, _j, _m) in free_pairs:
                pairs = (("A", "T"), ("T", "Dep")) if y != x else (("A", "Dep"),)
                for kin, kout in pairs:
                    su = (kin in evs.get(u, {}) and evs[u][kin] in S and
                          (kout not in evs[u] or evs[u][kout] not in S))
                    sv = (kin in evs.get(v, {}) and evs[v][kin] in S and
                          (kout not in evs[v] or evs[v][kout] not in S))
                    if su and sv:
                        return False
            return True

        safe = [v for v in minimal if is_safe(webs[v])]
        if not safe:
            results.add(False)
            count[0] += 1
            return
        pos = oi.topo_positions(forced)

        def decode(e):
            for v in range(inst.n):
                L = oi.L(v)
                if offset[v] + 1 <= e <= offset[v] + L:
                    return (v, e - offset[v])
            raise PeelStuck("decode")
        for w in safe:
            S = webs[w]
            evlist = sorted((pos[decode(e)], decode(e)) for e in S)
            state = list(gamma)
            newpos = [0] * inst.n
            ok = True
            for _, (v, p) in evlist:
                col = oi.P[v][p]
                if any(state[u2] == col for u2 in cur.adj[v]):
                    raise PeelStuck(f"improper in branch {w}")
                state[v] = col
                newpos[v] = max(newpos[v], p)
            rec([oi.P[v][newpos[v]] for v in range(inst.n)], depth + 1)

    rec(list(inst.alpha), 0)
    return results, count[0]


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 99
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    rng = random.Random(seed)
    stats = Counter()
    Rs = [(f"others_{i}", load_dot(f"data/n11_none/others/others_{i}.dot"))
          for i in [1, 5, 9]] + [("R_test", R_TEST)]
    for name, R in Rs:
        sp = spines(R)
        if len(sp) != 1:
            continue
        for it in range(iters):
            for fam, n, edges in graph_family(rng):
                col = sample_coloring(R, sp[0][0], n, edges, rng,
                                      p_cross=0.75, p_plug=0.15)
                if col is None:
                    continue
                inst = Instance(n, edges, col[0], col[1], R)
                oi = OrientInstance(inst)
                nfree = sum(1 for cc in oi.conflicts
                            if oi.usable(cc) == (True, True))
                if nfree > 10:
                    continue
                gt = brute_orient(inst)
                stats["n"] += 1
                try:
                    res, cnt = all_picks_solve(inst, sp[0], cap)
                except PeelStuck as ex:
                    stats["STUCK"] += 1
                    print("STUCK", name, fam, edges, col, ex)
                    continue
                stats["branches"] += cnt
                if len(res) == 2:
                    stats["NONCONFLUENT"] += 1
                    print("NONCONFLUENT", name, fam, edges, col, "gt=", gt)
                elif res and (True in res) != gt:
                    stats["WRONG"] += 1
                    print("WRONG", name, fam, edges, col, "gt=", gt, res)
        print(f"{name}: {dict(stats)}", flush=True)
    print("== TOTAL ==", dict(stats))


if __name__ == "__main__":
    main()
