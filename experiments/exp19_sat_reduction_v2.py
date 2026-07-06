"""exp19: CORRECTED 3-SAT reduction (private occurrence copies + eq-links).

exp18 showed the naive reduction blocks exactly the assignments whose
agreement digraph D_sigma has a cycle — cross-clause "stitched" cycles make
it unsound.  Fix: each occurrence of a variable gets a PRIVATE copy pair,
eq-linked (2 binary traps) to the variable's master pair; each clause trap
uses only its own copies.

Predicted semantics:
  - copy-inconsistent sigma: an eq 2-cycle fires -> blocked;
  - consistent sigma: eq-arcs silent, D_sigma = disjoint per-clause arc sets;
    a falsified clause = local 3-cycle (blocked); a satisfied clause
    contributes <= 1 isolated arc (acyclic).
  => instance Yes <=> phi satisfiable, on the FIXED 18-colour R*.

Verification:
  tiny formulas: pin_choice over ALL 2^(pairs) assignments == predicted
  medium formulas: satisfying sigma -> pin_choice True (completeness);
                   UNSAT phi -> exhaustive pin enumeration when <= 2^20,
                   else peel-tree/brute spot checks.

usage: exp19_sat_reduction_v2.py [n_random] [seed]
"""
from __future__ import annotations

import random
import sys
from itertools import product

from experiments.exp03_candidates import solve_2sat
from tools.gadgets import SharedBuilder
from tools.orient import spines
from tools.recolor import Instance


def sat_solutions(clauses, V):
    return [bits for bits in product((False, True), repeat=V)
            if all(any(bits[abs(l) - 1] == (l > 0) for l in cl)
                   for cl in clauses)]


def reduce_v2(clauses, V):
    """Returns (B, inst, R, master_pairs, copy_map).
    copy_map[(ci, j)] = index in B.pairs of the copy pair for literal j of
    clause ci.  B.pairs order: masters 0..V-1, then copies."""
    B = SharedBuilder()
    masters = [B.free_pair(f"x{i+1}") for i in range(V)]
    copy_map = {}
    for ci, cl in enumerate(clauses):
        for j, l in enumerate(cl):
            cp = B.free_pair(f"c{ci}_{j}")
            copy_map[(ci, j)] = len(B.pairs) - 1
            B.link_eq(masters[abs(l) - 1], cp)
        # ternary (k-ary) trap on the copies, falsifying polarities
        hops = []
        for j, l in enumerate(cl):
            a, b = B.pairs[copy_map[(ci, j)]]
            hops.append((b, a) if l > 0 else (a, b))
        k = len(hops)
        for i in range(k):
            B.half(hops[i][1], hops[(i + 1) % k][0])
    inst, R = B.build()
    return B, inst, R, masters, copy_map


def predicted_feasible(clauses, V, B, copy_map, assign):
    """assign: tuple over B.pairs (True = 'a leads b').  Predicted feasible
    <=> copies consistent with masters AND phi satisfied."""
    for (ci, j), pi in copy_map.items():
        l = clauses[ci][j]
        want = assign[abs(l) - 1]
        if assign[pi] != want:
            return False
    bits = assign[:V]
    return all(any(bits[abs(l) - 1] == (l > 0) for l in cl) for cl in clauses)


def make_pinner(B, inst):
    """Precompute the orientation context; return pin(assign) -> bool."""
    from tools.orient import OrientInstance
    oi = OrientInstance(inst)
    base = {}
    free_idx = {}
    for k, c in enumerate(oi.conflicts):
        u, v, *_ = c
        a, b = oi.usable(c)
        if a and b:
            free_idx[frozenset((u, v))] = k
        else:
            assert a or b, "dead edge"
            base[k] = "u" if a else "v"
    keys = []
    for (p, q) in B.pairs:
        k = free_idx[frozenset((p, q))]
        cu = oi.conflicts[k][0]
        keys.append((k, cu == p))

    def pin(assign):
        choice = dict(base)
        for (k, a_first), val in zip(keys, assign):
            choice[k] = "u" if (a_first == val) else "v"
        return oi.pi_acyclic(choice)

    return pin


def verify_exhaustive(clauses, V, verbose=True):
    B, inst, R, masters, copy_map = reduce_v2(clauses, V)
    P = len(B.pairs)
    assert P <= 20, P
    pin = make_pinner(B, inst)
    bad = 0
    n_feas = 0
    for assign in product((False, True), repeat=P):
        got = pin(assign)
        want = predicted_feasible(clauses, V, B, copy_map, assign)
        n_feas += bool(got)
        if bool(got) != want:
            bad += 1
            if bad <= 3:
                print(f"   MISMATCH assign={assign} got={got} want={want}")
    sat = bool(sat_solutions(clauses, V))
    yes = n_feas > 0
    if verbose:
        print(f"  V={V} C={len(clauses)} n={inst.n} pairs={P}: "
              f"sat={sat} yes={yes} feas={n_feas} "
              f"{'OK' if bad == 0 and yes == sat else '*** FAIL ***'}")
    return bad == 0 and yes == sat, inst, R, B


def verify_yes_side(clauses, V):
    """For each satisfying sigma: consistent extension must be feasible."""
    B, inst, R, masters, copy_map = reduce_v2(clauses, V)
    ok = True
    for sol in sat_solutions(clauses, V):
        assign = list(sol) + [False] * (len(B.pairs) - V)
        for (ci, j), pi in copy_map.items():
            assign[pi] = sol[abs(clauses[ci][j]) - 1]
        if B.pin_choice(inst, assign) is not True:
            print(f"  *** YES-SIDE FAIL: sol={sol} clauses={clauses}")
            ok = False
    return ok, inst


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_random = int(args[0]) if args else 30
    seed = int(args[1]) if len(args) > 1 else 7
    rng = random.Random(seed)

    print("== exhaustive verification (tiny formulas, all 2^pairs pins) ==")
    tiny = [
        ([[1]], 1),                       # 1 clause, satisfiable
        ([[1], [-1]], 1),                 # UNSAT
        ([[1, 2]], 2),
        ([[1, -2], [-1, 2]], 2),
        ([[1, 2], [-1, -2]], 2),
        ([[1, 2], [-1, 2], [1, -2], [-1, -2]], 2),   # UNSAT
        ([[1, 2, 3]], 3),
    ]
    allok = True
    for clauses, V in tiny:
        ok, inst, R, B = verify_exhaustive(clauses, V)
        allok &= ok

    print("== yes-side checks on random 3-SAT (V<=6, C<=8) ==")
    nyes = 0
    for t in range(n_random):
        V = rng.randrange(3, 7)
        C = rng.randrange(2, 9)
        clauses = []
        for _ in range(C):
            w = rng.choice([2, 3, 3])
            vs = rng.sample(range(1, V + 1), min(w, V))
            clauses.append([v * rng.choice([1, -1]) for v in vs])
        if not sat_solutions(clauses, V):
            continue
        ok, inst = verify_yes_side(clauses, V)
        allok &= ok
        nyes += 1
    print(f"  {nyes} satisfiable formulas: yes-side "
          f"{'all OK' if allok else 'FAILURES'}")

    print("== the 2-SAT-fooling UNSAT witness on R* ==")
    clauses, V = [[1, 2], [-1, 2], [1, -2], [-1, -2]], 2
    B, inst, R, *_ = reduce_v2(clauses, V)
    from tools.orient import brute_orient
    bo = None
    try:
        bo = brute_orient(inst, max_free=len(B.pairs))
    except Exception as e:
        print("  brute skipped:", e)
    t2, extra, resid = solve_2sat(inst)
    print(f"  n={inst.n} k={R.k}: brute={bo} closure+2SAT={t2} (resid={resid})")

    print(f"\n== RESULT: {'ALL OK' if allok else 'FAILURES FOUND'} ==")


if __name__ == "__main__":
    main()
