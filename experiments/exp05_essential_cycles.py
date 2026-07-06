"""exp05: hunt for ESSENTIAL >=3-free-arc obstructions on single-saddle R.

For every generated instance, after forcing closure, enumerate ALL assignments
of the residual free edges.  An assignment sigma is ESSENTIAL-CYCLIC if
Pi(sigma) is cyclic but sigma violates no unit and no pairwise constraint
(i.e., for every pair of chosen bundles, Pi_bg + the two bundles is acyclic).

If essential-cyclic assignments never exist, then every Pi-cycle contains a
<=2-free-arc sub-obstruction and closure+2SAT is exact (Collapse Lemma).
We record them even in Yes-instances (they show the mechanism exists).

Usage: exp05_essential_cycles.py [iters] [seed] [Rlist]
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from itertools import product

from experiments.exp03_candidates import PiSolver
from experiments.exp04_saddle_search import graph_family, sample_coloring
from tools.orient import brute_orient, load_dot, spines
from tools.recolor import Instance


def essential_scan(inst):
    """Returns (resid, n_acyclic, n_cyclic, essential_list, gt)."""
    ps = PiSolver(inst)
    v, data = ps.analyze()
    if v == "No":
        return None
    choice, free = data
    if len(free) < 3:
        return None
    oi = ps.oi
    # precompute pairwise infeasible combos vs closed background
    bad_pairs = set()
    for a in range(len(free)):
        for b in range(a + 1, len(free)):
            for oa, ob in product("uv", repeat=2):
                trial = dict(choice)
                trial[free[a]] = oa
                trial[free[b]] = ob
                if not oi.pi_acyclic_partial(trial):
                    bad_pairs.add((free[a], oa, free[b], ob))
    ess = []
    n_ac = n_cy = 0
    for combo in product("uv", repeat=len(free)):
        full = dict(choice)
        full.update(zip(free, combo))
        if oi.pi_acyclic_partial(full):
            n_ac += 1
            continue
        n_cy += 1
        violated = False
        for a in range(len(free)):
            for b in range(a + 1, len(free)):
                if (free[a], combo[a], free[b], combo[b]) in bad_pairs:
                    violated = True
                    break
            if violated:
                break
        if not violated:
            ess.append(combo)
    gt = n_ac > 0
    return len(free), n_ac, n_cy, ess, gt


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    rlist = ([int(x) for x in sys.argv[3].split(",")]
             if len(sys.argv) > 3 else [1, 2, 5, 6, 7, 8])
    rng = random.Random(seed)
    stats = Counter()
    found = []
    for i in rlist:
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        c = spines(R)[0][0]
        for it in range(iters):
            for fam, n, edges in graph_family(rng):
                col = sample_coloring(R, c, n, edges, rng, p_cross=0.7)
                if col is None:
                    continue
                inst = Instance(n, edges, col[0], col[1], R)
                try:
                    res = essential_scan(inst)
                except RuntimeError:
                    continue
                if res is None:
                    continue
                resid, n_ac, n_cy, ess, gt = res
                stats["scanned"] += 1
                stats[f"resid{min(resid,6)}"] += 1
                if ess:
                    stats["with_essential"] += 1
                    stats["essential_total"] += len(ess)
                    found.append((f"others_{i}", fam, edges, col, gt,
                                  len(ess), resid))
                    if not gt:
                        stats["essential_in_No"] += 1
    print(dict(stats))
    for rec in found[:15]:
        name, fam, edges, col, gt, ne, resid = rec
        print(f"-- essential x{ne} (resid={resid}, gt={'Yes' if gt else 'No'}) "
              f"{name}/{fam}")
        print(f"   edges={edges}")
        print(f"   alpha={col[0]}")
        print(f"   beta ={col[1]}")


if __name__ == "__main__":
    main()
