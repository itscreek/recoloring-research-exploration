"""exp04: adversarial candidate testing on single-saddle-spine R.

Generates crosser-rich instances (many tokens crossing the saddle colour c,
plus plugs sitting at c and local tokens) on structured graphs (cycles,
chorded cycles, K4, K23, theta, prism, random), and compares:
    brute_orient (ground truth)  vs  solve_topo  vs  solve_2sat.
Any 2SAT-vs-brute mismatch is printed in full (these would be the essential
>=3-free-arc obstructions that break pairwise reasoning).

Usage: exp04_saddle_search.py [n_iter_per_R] [seed]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp03_candidates import solve_2sat, solve_topo
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.recolor import Instance, exact_reachable

SADDLE_RS = [1, 2, 5, 6, 7, 8]


def graph_family(rng):
    fams = []
    for L in (4, 5, 6, 7, 8):
        fams.append((f"C{L}", L, [(i, (i + 1) % L) for i in range(L)]))
    for L in (5, 6, 7, 8):
        base = [(i, (i + 1) % L) for i in range(L)]
        u = rng.randrange(L)
        v = (u + rng.randrange(2, L - 1)) % L
        if u != v and (min(u, v), max(u, v)) not in {(min(a, b), max(a, b)) for a, b in base}:
            fams.append((f"C{L}+ch", L, base + [(u, v)]))
    fams.append(("K4", 4, [(a, b) for a in range(4) for b in range(a + 1, 4)]))
    fams.append(("K23", 5, [(a, b) for a in (0, 1) for b in (2, 3, 4)]))
    fams.append(("theta", 6, [(0, 1), (1, 2), (0, 3), (3, 2), (0, 4), (4, 5), (5, 2)]))
    fams.append(("prism", 6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3),
                              (0, 3), (1, 4), (2, 5)]))
    n = rng.randrange(5, 9)
    redges = [(a, b) for a in range(n) for b in range(a + 1, n)
              if rng.random() < 0.45]
    fams.append((f"rand{n}", n, redges))
    return fams


def sample_coloring(R, c, n, edges, rng, p_cross=0.55, p_plug=0.15):
    """Type-structured sampler.  Crossers are typed by (entry branch, exit
    branch): a free edge needs both branches to differ, a shared branch gives
    a forced convoy edge.  Also plugs (alpha=c or beta=c) and local tokens."""
    entries = sorted(R.inn[c])
    exits = sorted(R.out[c])
    # strict ancestors through entry e / strict descendants through exit x
    anc_by = {e: [a for a in range(R.k) if R.leq(a, e)] for e in entries}
    dec_by = {x: [d for d in range(R.k) if R.leq(x, d)] for x in exits}
    anc = [a for a in range(R.k) if R.leq(a, c) and a != c]
    dec = [d for d in range(R.k) if R.leq(c, d) and d != c]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    for _ in range(400):
        alpha = [None] * n
        beta = [None] * n
        ok = True
        for v in range(n):
            r = rng.random()
            if r < p_cross and anc and dec:
                e = rng.choice(entries)
                x = rng.choice(exits)
                cand = [(a, b) for a in anc_by[e] for b in dec_by[x]]
            elif r < p_cross + p_plug:
                cand = ([(c, b) for b in dec + [c]] +
                        [(a, c) for a in anc])
            else:
                cand = [(a, b) for a in range(R.k) for b in range(R.k)
                        if R.leq(a, b)]
            rng.shuffle(cand)
            placed = False
            for (a, b) in cand[:40]:
                if all(alpha[w] != a for w in adj[v] if w < v) and \
                   all(beta[w] != b for w in adj[v] if w < v):
                    alpha[v], beta[v] = a, b
                    placed = True
                    break
            if not placed:
                ok = False
                break
        if ok:
            return alpha, beta
    return None


def run_R(name, R, iters, rng, exact_every=37):
    c = spines(R)[0][0]
    stats = Counter()
    bad = []
    for it in range(iters):
        for fam, n, edges in graph_family(rng):
            col = sample_coloring(R, c, n, edges, rng)
            if col is None:
                continue
            inst = Instance(n, edges, col[0], col[1], R)
            oi = OrientInstance(inst)
            nfree = sum(1 for cc in oi.conflicts
                        if oi.usable(cc) == (True, True)) if oi.pr_ok else 0
            if nfree > 13:
                continue
            gt = brute_orient(inst)
            t = solve_topo(inst)
            b, _, resid = solve_2sat(inst)
            stats["n"] += 1
            stats["yes"] += gt
            stats[f"free{min(nfree,5)}"] += 1
            stats[f"resid{min(resid,5)}"] += 1
            stats["resid>0"] += (resid > 0)
            if resid >= 3:
                stats["resid3+_no"] += (not gt)
            if (b == "Yes") != gt:
                stats["2sat_mismatch"] += 1
                bad.append(("2SAT", name, fam, edges, col, gt, b))
            if t != gt:
                stats["topo_mismatch"] += 1
                bad.append(("TOPO", name, fam, edges, col, gt, t))
            if stats["n"] % exact_every == 0:
                try:
                    e = exact_reachable(inst)
                    stats["exact_checked"] += 1
                    if e != gt:
                        stats["EXACT_BRUTE_MISMATCH"] += 1
                        bad.append(("EXACT", name, fam, edges, col, e, gt))
                except Exception:
                    pass
    return stats, bad


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    rng = random.Random(seed)
    grand = Counter()
    allbad = []
    for i in SADDLE_RS:
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        st, bad = run_R(f"others_{i}", R, iters, rng)
        grand.update(st)
        allbad.extend(bad)
        print(f"others_{i}: {dict(st)}")
    print("== TOTAL ==", dict(grand))
    for rec in allbad[:20]:
        kind, name, fam, edges, col, gt, got = rec
        print(f"-- {kind} mismatch on {name}/{fam}: gt={gt} got={got}")
        print(f"   edges={edges}")
        print(f"   alpha={col[0]}")
        print(f"   beta ={col[1]}")
    if not allbad:
        print("no mismatches.")


if __name__ == "__main__":
    main()
