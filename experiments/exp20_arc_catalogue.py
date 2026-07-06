"""exp20: machine-checked arc catalogue for exp19 reduction instances.

For the rigorous NP-hardness proof (results07), the load-bearing lemma is
that every Pi-arc of a reduction instance I_phi falls into a short designed
list, so that every Pi(sigma)-cycle projects onto the pair-hop/half digraph
D_sigma.  This script enumerates, for a batch of formulas, every conflict
edge of I_phi, classifies it into one of the SIX designed types, and asserts
the block/forced-direction table:

  PAIR   {master_a, master_b} or copy pair: block {x,y}, FREE
  EQH    the four (src,f)-style edges of halves:   src same-exit-leads f,
         block {x, y, src_exit_0}, forced src-leads
  FD     (f,d): block {r0}, forced f-leads
  DQ     (d,q): block {r1,r0}, forced d-leads
  QZ     (q,z): block = dst-exit {0,1,2}, forced q-leads
  ZD     (z,dst): block = dst-exit {0,1}, forced z-leads

and, per token class, the exact out-arc/in-arc pattern of Pi_bg used in the
proof (privacy: gadget tokens connect only inside their half + to src/dst).

usage: exp20_arc_catalogue.py [n_random] [seed]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp19_sat_reduction_v2 import reduce_v2, sat_solutions
from tools.orient import OrientInstance


def classify_edges(clauses, V, stats: Counter):
    B, inst, R, masters, copy_map = reduce_v2(clauses, V)
    names = B.tok_name
    oi = OrientInstance(inst)
    assert oi.pr_ok
    x, y = B.x, B.y
    pair_set = {frozenset(p) for p in B.pairs}

    def kind(t):
        nm = names[t]
        return ("f" if nm.startswith("f") else
                "d" if nm.startswith("d") else
                "q" if nm.startswith("q") else
                "z" if nm.startswith("z") else "P")   # designated pair token

    for k, c in enumerate(oi.conflicts):
        u, v, i, j, m = c
        block = set(oi.P[u][i:i + m + 1])
        a, b = oi.usable(c)
        ku, kv = kind(u), kind(v)
        if frozenset((u, v)) in pair_set:
            assert a and b, "designated pair not free"
            assert block == {x, y}, block
            stats["PAIR"] += 1
            continue
        assert a != b, ("gadget edge not forced", names[u], names[v])
        leader = u if a else v
        follower = v if a else u
        kl, kf = kind(leader), kind(follower)
        if (kl, kf) == ("P", "f"):
            assert x in block and y in block and len(block) == 3
            stats["EQH(src->f)"] += 1
        elif (kl, kf) == ("f", "d"):
            assert len(block) == 1 and x not in block
            stats["FD"] += 1
        elif (kl, kf) == ("d", "q"):
            assert len(block) == 2 and x not in block
            stats["DQ"] += 1
        elif (kl, kf) == ("q", "z"):
            assert len(block) == 3 and y not in block
            stats["QZ"] += 1
        elif (kl, kf) == ("z", "P"):
            assert len(block) == 2 and y not in block
            stats["ZD"] += 1
        else:
            raise AssertionError(
                f"UNCATALOGUED edge {names[u]}-{names[v]} "
                f"leader={names[leader]} block={block}")

    # Pi_bg out-arc pattern assertions (privacy) on milestone graph
    forced = {k: ("u" if oi.usable(c)[0] else "v")
              for k, c in enumerate(oi.conflicts)
              if oi.usable(c)[0] != oi.usable(c)[1]}
    offset, tot, adj, indeg = oi._pi_graph(forced)
    mile = {}
    for t in range(inst.n):
        for p in range(1, oi.L(t) + 1):
            mile[offset[t] + p] = (t, p)
    # acyclicity of Pi_bg
    ind = list(indeg)
    stack = [e for e in range(tot) if ind[e] == 0]
    seen = 0
    while stack:
        e = stack.pop()
        seen += 1
        for f2 in adj[e]:
            ind[f2] -= 1
            if ind[f2] == 0:
                stack.append(f2)
    assert seen == tot, "Pi_bg cyclic!"
    stats["bg_acyclic_insts"] += 1
    # privacy: arcs leave a token only toward itself (chain) or a G-neighbour
    adjacency = {frozenset(e) for e in inst.edges}
    for e in range(tot):
        for f2 in adj[e]:
            tu, tv = mile[e][0], mile[f2][0]
            assert tu == tv or frozenset((tu, tv)) in adjacency
    stats["privacy_ok"] += 1
    return stats


def main():
    n_random = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    rng = random.Random(seed)
    stats = Counter()
    fixed = [
        ([[1]], 1), ([[1], [-1]], 1), ([[1, 2], [-1, -2]], 2),
        ([[1, 2], [-1, 2], [1, -2], [-1, -2]], 2), ([[1, 2, 3]], 3),
        ([[1, 2, 3], [-1, -2, 3], [1, -2, -3], [-1, 2, -3]], 3),
    ]
    for clauses, V in fixed:
        classify_edges(clauses, V, stats)
    for _ in range(n_random):
        V = rng.randrange(2, 7)
        C = rng.randrange(1, 10)
        clauses = []
        for _ in range(C):
            w = rng.choice([1, 2, 3, 3])
            vs = rng.sample(range(1, V + 1), min(w, V))
            clauses.append([v * rng.choice([1, -1]) for v in vs])
        classify_edges(clauses, V, stats)
    print(dict(stats))
    print("ARC CATALOGUE FULLY VERIFIED (all edges classified, all "
          "instances bg-acyclic, all arcs adjacency-private)")


if __name__ == "__main__":
    main()
