"""exp06: test BG-COMPLETENESS on short-spined multitrees.

Claim under test (the Saddle-Collapse corollary, extended to M<=1):
    For R whose unique spine corridor has NO internal cells,
    (G,alpha,beta) is Yes  <=>  PR holds, no conflict edge is dead
    (both orientations unusable), and Pi_bg := chains + forced bundles
    is acyclic.

This is much stronger than closure+2SAT: it says free-edge interactions can
never produce a No beyond the background check.  Ground truth: brute_orient.

Tested on: others_1..9 (incl. others_9, M=1; others_3/4 have two nested
corridors - included to probe the nested case), plus random single-short-spine
polytrees, with the typed crosser/plug/local sampler.

Usage: exp06_bg_completeness.py [iters] [seed]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

import networkx as nx

from experiments.exp04_saddle_search import graph_family, sample_coloring
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.recolor import Instance, Recolorability, exact_reachable


def solve_bg_only(inst: Instance) -> bool:
    """PR + no-dead-edge + Pi_bg acyclicity.  No closure, no 2-SAT."""
    oi = OrientInstance(inst)
    if not oi.pr_ok:
        return False
    forced = {}
    for k, c in enumerate(oi.conflicts):
        a, b = oi.usable(c)
        if not a and not b:
            return False
        if a != b:
            forced[k] = "u" if a else "v"
    return oi.pi_acyclic_partial(forced)


def random_short_spine_polytree(k, rng, want_saddle=None):
    """Random polytree with exactly one spine whose corridor has M<=1."""
    for _ in range(4000):
        prufer = [rng.randrange(k) for _ in range(k - 2)] if k > 2 else []
        tree = nx.from_prufer_sequence(prufer) if k > 2 else nx.path_graph(k)
        arcs = []
        for u, v in tree.edges():
            arcs.append((u, v) if rng.random() < 0.5 else (v, u))
        R = Recolorability(k, arcs)
        sp = spines(R)
        if len(sp) != 1:
            continue
        x, y = sp[0]
        M = len(R.path(x, y)) - 1
        if want_saddle is True and M != 0:
            continue
        if want_saddle is False and M != 1:
            continue
        if M > 1:
            continue
        return R
    return None


def run_R(name, R, iters, rng, stats, bad, exact_every=53):
    sps = spines(R)
    c = sps[0][0]
    for it in range(iters):
        for fam, n, edges in graph_family(rng):
            col = sample_coloring(R, c, n, edges, rng,
                                  p_cross=rng.choice([0.45, 0.65, 0.8]),
                                  p_plug=rng.choice([0.1, 0.25]))
            if col is None:
                continue
            inst = Instance(n, edges, col[0], col[1], R)
            oi = OrientInstance(inst)
            if oi.pr_ok:
                nfree = sum(1 for cc in oi.conflicts
                            if oi.usable(cc) == (True, True))
                if nfree > 13:
                    continue
            gt = brute_orient(inst)
            bg = solve_bg_only(inst)
            stats["n"] += 1
            stats["yes"] += gt
            if bg != gt:
                stats["MISMATCH"] += 1
                bad.append((name, fam, edges, col, gt, bg))
            if stats["n"] % exact_every == 0:
                try:
                    if exact_reachable(inst) != gt:
                        stats["EXACT_MISMATCH"] += 1
                        bad.append((name + "/EXACT", fam, edges, col, gt, None))
                except Exception:
                    pass


def main():
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    rng = random.Random(seed)
    stats = Counter()
    bad = []
    for i in range(1, 10):
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        run_R(f"others_{i}", R, iters, rng, stats, bad)
        print(f"after others_{i}: {dict(stats)}", flush=True)
    for t in range(8):
        R = random_short_spine_polytree(rng.randrange(7, 12), rng,
                                        want_saddle=(t % 2 == 0))
        if R is None:
            continue
        run_R(f"rand{t}(k={R.k},sp={spines(R)})", R, max(2, iters // 3),
              rng, stats, bad)
    print("== TOTAL ==", dict(stats))
    for rec in bad[:25]:
        name, fam, edges, col, gt, bg = rec
        print(f"-- MISMATCH {name}/{fam}: gt={gt} bg={bg}")
        print(f"   edges={edges}")
        print(f"   alpha={col[0]}")
        print(f"   beta ={col[1]}")
    if not bad:
        print("no mismatches.")


if __name__ == "__main__":
    main()
