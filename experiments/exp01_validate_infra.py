"""exp01: Phase-0 validation of the re-implemented orientation machinery.

Checks, in order:
 1. FTMR vs PRGAnalyzer on the 9 regenerated n=11 satisfies-none polytrees
    (both must report CP=CV=NCE=False).
 2. brute_orient == exact_reachable on random instances over a spread of R
    (others_1..9, random polytrees n=8..10, an arborescence, a path).
 3. Structured No-instances: realized stuck cycles from the blocking subgraph
    (research_note §3.2/§9).  Requires exact=No, brute=No, and the naive
    pairwise 2-SAT relaxation = Yes (the documented false positive).
 4. The known others_9 Yes-witness (report §3.1) to pin down vertex labels.
"""
from __future__ import annotations

import random
import sys
from itertools import combinations

import networkx as nx

from tools.ftmr import check_edges
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.prg_conditions import PRGAnalyzer
from tools.recolor import (Instance, PathRelationGraph, Recolorability,
                           exact_reachable, greedy)

OTHERS = [f"data/n11_none/others/others_{i}.dot" for i in range(1, 10)]


# ----------------------------------------------------------------------------
# blocking subgraph & stuck-cycle realization (research_note §9)
# ----------------------------------------------------------------------------

def blocking_subgraph(R: Recolorability) -> nx.DiGraph:
    prg = PathRelationGraph(R)
    out2 = prg.remove_2cycles_out()
    B = nx.DiGraph()
    B.add_nodes_from(range(len(prg.verts)))
    for p in range(len(prg.verts)):
        a, b = prg.verts[p]
        if a == b:
            continue
        ap = R.next_color(a, b)
        for q in out2[p]:
            c, d = prg.verts[q]
            if R.in_interval(ap, c, d):
                B.add_edge(p, q)
    B.graph["prg"] = prg
    return B


def stuck_cycles(R: Recolorability, length_bound=6, max_count=30):
    B = blocking_subgraph(R)
    prg = B.graph["prg"]
    out = []
    for cyc in nx.simple_cycles(B, length_bound=length_bound):
        if len(cyc) < 3:
            continue
        out.append([prg.verts[i] for i in cyc])
        if len(out) >= max_count:
            break
    return out


def realize_cycle(R: Recolorability, cycle_intervals) -> Instance:
    """Cycle of PRG intervals -> instance on C_k with alpha_i=s(p_i),
    beta_i=t(p_i)."""
    k = len(cycle_intervals)
    edges = [(i, (i + 1) % k) for i in range(k)]
    alpha = [p[0] for p in cycle_intervals]
    beta = [p[1] for p in cycle_intervals]
    return Instance(k, edges, alpha, beta, R)


# ----------------------------------------------------------------------------
# naive pairwise 2-SAT relaxation (the documented-wrong algorithm, for the
# regression only)
# ----------------------------------------------------------------------------

def naive_2sat(inst: Instance):
    """Units from single-bundle cycles + binary clauses from pairwise-bundle
    cycles; no global acyclicity check of the forced sub-orientation.
    Documented false-positive on realized stuck cycles."""
    oi = OrientInstance(inst)
    if not oi.pr_ok:
        return False
    K = len(oi.conflicts)
    allowed = []
    for k, c in enumerate(oi.conflicts):
        a, b = oi.usable(c)
        opts = [o for o, ok in (("u", a), ("v", b)) if ok]
        if not opts:
            return False
        allowed.append(opts)

    def cyclic(ks_choice):
        # acyclicity of chains + the given bundles only
        full = {k: allowed[k][0] for k in range(K)}
        # build Pi with ONLY chains + bundles in ks_choice: emulate by giving
        # every other conflict an empty bundle -> easiest: temporary instance
        return not _pi_acyclic_subset(oi, ks_choice)

    # units
    for k in range(K):
        allowed[k] = [o for o in allowed[k] if not cyclic({k: o})]
        if not allowed[k]:
            return False
    # binary clauses -> implication digraph on literals (k, o)
    imp = nx.DiGraph()
    lits = [(k, o) for k in range(K) for o in allowed[k]]
    imp.add_nodes_from(lits)
    for k, l in combinations(range(K), 2):
        for ok in allowed[k]:
            for ol in allowed[l]:
                if cyclic({k: ok, l: ol}):
                    # ¬(ok ∧ ol): ok -> other(l), ol -> other(k)
                    for (x, ox), (y, oy) in (((k, ok), (l, ol)),
                                             ((l, ol), (k, ok))):
                        others = [o for o in allowed[y] if o != oy]
                        if not others:
                            imp.add_edge((x, ox), ("FALSE", None))
                        else:
                            imp.add_edge((x, ox), (y, others[0]))
    # 2-SAT via implication closure: a literal forcing FALSE or both a var's
    # literals forced false -> that literal unusable; iterate
    changed = True
    while changed:
        changed = False
        for k in range(K):
            keep = []
            for o in allowed[k]:
                bad = False
                if imp.has_node((k, o)):
                    reach = nx.descendants(imp, (k, o)) | {(k, o)}
                    if ("FALSE", None) in reach:
                        bad = True
                    else:
                        for l in range(K):
                            opts = {x for x in reach
                                    if isinstance(x[0], int) and x[0] == l}
                            if len(opts) >= 2:
                                bad = True  # forces both orientations of l
                                break
                if not bad:
                    keep.append(o)
            if keep != allowed[k]:
                allowed[k] = keep
                changed = True
                if not keep:
                    return False
    return True


def _pi_acyclic_subset(oi: OrientInstance, ks_choice) -> bool:
    offset = []
    tot = 0
    for v in range(oi.inst.n):
        offset.append(tot - 1)
        tot += oi.L(v)
    adj = [[] for _ in range(tot)]
    indeg = [0] * tot

    def add(a, b):
        (va, pa), (vb, pb) = a, b
        if pa == 0:
            return
        assert pb >= 1
        x, y = offset[va] + pa, offset[vb] + pb
        adj[x].append(y)
        indeg[y] += 1

    for v in range(oi.inst.n):
        for p in range(1, oi.L(v)):
            add((v, p), (v, p + 1))
    for k, o in ks_choice.items():
        for a, b in oi.bundle(oi.conflicts[k], o):
            add(a, b)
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


# ----------------------------------------------------------------------------
# random instance generation
# ----------------------------------------------------------------------------

def random_instance(R: Recolorability, n, m, rng) -> Instance | None:
    edges = set()
    while len(edges) < m:
        u, v = rng.sample(range(n), 2)
        edges.add((min(u, v), max(u, v)))
    edges = sorted(edges)
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    for _ in range(200):
        alpha = []
        ok = True
        for v in range(n):
            opts = [c for c in range(R.k)
                    if all(alpha[w] != c for w in adj[v] if w < v)]
            if not opts:
                ok = False
                break
            alpha.append(rng.choice(opts))
        if not ok:
            continue
        beta = []
        for v in range(n):
            opts = [c for c in range(R.k) if R.leq(alpha[v], c)
                    and all(beta[w] != c for w in adj[v] if w < v)]
            if not opts:
                ok = False
                break
            beta.append(rng.choice(opts))
        if ok:
            return Instance(n, edges, alpha, beta, R)
    return None


def random_polytree(k, rng) -> Recolorability:
    # random labelled tree via Pruefer, random arc orientations
    prufer = [rng.randrange(k) for _ in range(k - 2)] if k > 2 else []
    tree = nx.from_prufer_sequence(prufer) if k > 2 else nx.path_graph(k)
    arcs = []
    for u, v in tree.edges():
        arcs.append((u, v) if rng.random() < 0.5 else (v, u))
    return Recolorability(k, arcs)


# ----------------------------------------------------------------------------
def main():
    rng = random.Random(20260702)
    fails = 0

    # ---- 1. FTMR vs PRGAnalyzer on the 9 satisfies-none ----
    print("== 1. condition cross-check (9 others) ==")
    for path in OTHERS:
        R = load_dot(path)
        fres = check_edges(R.k, R.arcs)
        an = PRGAnalyzer(R)
        py = (an.global_cp(), an.global_cv(), an.global_nce())
        cxx = (fres.CP, fres.CV, fres.NCE)
        tag = "OK" if (py == cxx == (False, False, False)) else "MISMATCH"
        if tag != "OK":
            fails += 1
        print(f"  {path.split('/')[-1]:14s} ftmr={cxx} py={py} "
              f"spines={spines(R)} {tag}")

    # ---- 2. brute_orient vs exact on random instances ----
    print("== 2. brute_orient vs exact (random) ==")
    Rs = [(p.split("/")[-1][:-4], load_dot(p)) for p in OTHERS]
    Rs.append(("arbor", Recolorability(7, [(0, 1), (0, 2), (1, 3), (1, 4),
                                           (2, 5), (2, 6)])))
    Rs.append(("path", Recolorability(6, [(i, i + 1) for i in range(5)])))
    for i in range(6):
        Rs.append((f"rand{i}", random_polytree(rng.randrange(8, 12), rng)))
    total = mism = 0
    yes = no = 0
    for name, R in Rs:
        for _ in range(60):
            n = rng.randrange(3, 7)
            m = rng.randrange(n - 1, min(n * (n - 1) // 2, n + 3) + 1)
            inst = random_instance(R, n, m, rng)
            if inst is None:
                continue
            e = exact_reachable(inst)
            b = brute_orient(inst)
            total += 1
            yes += e
            no += not e
            if e != b:
                mism += 1
                print(f"  MISMATCH {name}: edges={inst.edges} "
                      f"alpha={inst.alpha} beta={inst.beta} exact={e} brute={b}")
    print(f"  {total} instances (yes={yes} no={no}), mismatches={mism}")
    fails += mism

    # ---- 3. realized stuck cycles ----
    print("== 3. realized stuck cycles (structured No) ==")
    n_stuck = n_bad = n_2sat_fooled = 0
    for name, R in Rs[:9]:
        for cyc in stuck_cycles(R, length_bound=6, max_count=8):
            inst = realize_cycle(R, cyc)
            if not inst.is_proper(inst.alpha) or not inst.is_proper(inst.beta):
                continue
            e = exact_reachable(inst)
            b = brute_orient(inst)
            g = greedy(inst)[0]
            s2 = naive_2sat(inst)
            n_stuck += 1
            if e or b or g != "No":
                n_bad += 1
                print(f"  UNEXPECTED {name} cyc={cyc} exact={e} brute={b} greedy={g}")
            if s2:
                n_2sat_fooled += 1
    print(f"  {n_stuck} realized stuck cycles; wrong verdicts={n_bad}; "
          f"naive-2SAT false-positives={n_2sat_fooled} (expected >0)")
    fails += n_bad
    if n_stuck > 0 and n_2sat_fooled == 0:
        print("  WARNING: naive 2-SAT was never fooled — regression not reproduced")

    # ---- 4. the known others_9 witness ----
    print("== 4. known others_9 Yes-witness (label check) ==")
    edges = [(i, (i + 1) % 9) for i in range(9)] + [(0, 4)]
    alpha = [1, 10, 2, 4, 5, 10, 8, 4, 7]
    beta = [3, 2, 9, 0, 6, 3, 9, 0, 6]
    hit = []
    for path in OTHERS:
        R = load_dot(path)
        try:
            inst = Instance(9, edges, alpha, beta, R)
            if not (inst.is_proper(alpha) and inst.is_proper(beta)
                    and inst.satisfies_PR()):
                continue
            e = exact_reachable(inst)
            b = brute_orient(inst)
            hit.append((path.split("/")[-1], e, b))
        except Exception:
            continue
    print(f"  valid under: {hit}")
    ok9 = any(e and b for _, e, b in hit)
    if not ok9:
        print("  WARNING: witness not reproduced — labels may differ from prior sessions")

    print("== SUMMARY ==")
    print(f"  hard failures: {fails}")
    return fails


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
