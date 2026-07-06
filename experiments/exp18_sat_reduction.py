"""exp18: 3-SAT -> Recoloring under the FIXED 18-colour single-short-spine
multitree R* (tools.gadgets.SharedBuilder).

Reduction: variable v -> free pair {va, vb} (o_v := "va leads vb");
clause (l1 v ... v lk) -> one k-ary trap blocking its falsifying combo
(positive literal -> hop (vb, va), negative -> hop (va, vb)).
Tokens: 2V + 4 * total clause size.  R* independent of the formula.

Verification per formula (ground truth = python SAT enumeration):
  (a) brute_orient(instance) == SAT(phi)
  (b) combo_report: feasible assignments == satisfying assignments EXACTLY
      (no spurious blocks, no missed blocks)
  (c) [--exact on tiny cases] exact_reachable agreement
  (d) deterministic safe-peeling verdict vs truth — mismatches EXPECTED now
      (NP-hardness kills poly peeling unless P=NP); record the first
      counterexample to confluence/determinism.

usage: exp18_sat_reduction.py [n_random] [seed] [--exact]
"""
from __future__ import annotations

import random
import sys
from itertools import product

from tools.gadgets import SharedBuilder
from tools.orient import brute_orient, spines
from tools.peel import PeelError, peel_solve
from tools.recolor import exact_reachable

Lit = int   # +v / -v, v >= 1


def sat_solutions(clauses, V):
    sols = []
    for bits in product((False, True), repeat=V):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in cl) for cl in clauses):
            sols.append(bits)
    return sols


def reduce_formula(clauses, V):
    B = SharedBuilder()
    pairs = [B.free_pair(f"v{i+1}") for i in range(V)]
    for cl in clauses:
        hops = []
        for l in cl:
            a, b = pairs[abs(l) - 1]
            hops.append((b, a) if l > 0 else (a, b))
        k = len(hops)
        for i in range(k):
            B.half(hops[i][1], hops[(i + 1) % k][0])
    inst, R = B.build()
    return B, inst, R


def verify_formula(clauses, V, do_exact=False, do_peel=True):
    B, inst, R = reduce_formula(clauses, V)
    sols = sat_solutions(clauses, V)
    bo = brute_orient(inst)
    ok = True
    if bo != bool(sols):
        print(f"  *** BRUTE MISMATCH: sat={bool(sols)} brute={bo} "
              f"clauses={clauses}")
        ok = False
    feas, blocked = B.combo_report(inst)
    feas_bits = set()
    for combo in feas:
        bits = tuple(t.startswith(f"v{i+1}a>") for i, t in enumerate(combo))
        feas_bits.add(bits)
    if feas_bits != set(sols):
        print(f"  *** COMBO MISMATCH on {clauses}:")
        print(f"      spurious blocks: {set(sols) - feas_bits}")
        print(f"      missed blocks  : {feas_bits - set(sols)}")
        ok = False
    peel_bad = None
    if do_peel:
        try:
            pv = peel_solve(inst, spines(R)[0])
            if pv != bo:
                peel_bad = ("verdict", pv, bo)
        except PeelError as e:
            peel_bad = ("error", str(e), bo)
    if do_exact:
        ex = exact_reachable(inst)
        assert ex == bo, ("EXACT MISMATCH", clauses)
        print(f"  exact={ex} confirmed (n={inst.n})")
    return ok, inst, peel_bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_random = int(args[0]) if args else 60
    seed = int(args[1]) if len(args) > 1 else 1
    do_exact = "--exact" in sys.argv
    rng = random.Random(seed)

    print("== fixed structured formulas ==")
    fixed = [
        # (clauses, V)
        ([[1, 2, 3]], 3),
        ([[1], [-1]], 1),                                  # unary UNSAT
        ([[1, 2], [-1, 2], [1, -2], [-1, -2]], 2),         # binary UNSAT
        ([[1, 2, 3], [-1, -2, 3], [1, -2, -3], [-1, 2, -3]], 3),
        ([list(p) for p in product((1, -1), (2, -2), (3, -3))], 3),  # all 8: UNSAT
        ([[1, 2, 3], [1, 2, -3], [1, -2, 3], [-1, 2, 3], [-1, -2, -3]], 3),
        ([[1, -2], [2, -3], [3, -1], [1, 2, 3], [-1, -2, -3]], 3),
    ]
    peel_fails = []
    allok = True
    for clauses, V in fixed:
        ok, inst, pb = verify_formula(clauses, V)
        sols = len(sat_solutions(clauses, V))
        print(f"  V={V} C={len(clauses)} n={inst.n}: sat_sols={sols} "
              f"{'OK' if ok else 'FAIL'}" + (f"  PEEL:{pb}" if pb else ""))
        allok &= ok
        if pb:
            peel_fails.append((clauses, V, pb))

    if do_exact:
        print("== exact cross-check on the smallest cases ==")
        verify_formula([[1, 2]], 2, do_exact=True)
        verify_formula([[1], [-1]], 1, do_exact=True)

    print(f"== {n_random} random formulas ==")
    for t in range(n_random):
        V = rng.randrange(2, 6)
        C = rng.randrange(1, 9)
        clauses = []
        for _ in range(C):
            w = rng.choice([1, 2, 2, 3, 3, 3])
            vs = rng.sample(range(1, V + 1), min(w, V))
            clauses.append([v * rng.choice([1, -1]) for v in vs])
        ok, inst, pb = verify_formula(clauses, V)
        allok &= ok
        if pb:
            peel_fails.append((clauses, V, pb))
        if not ok:
            print(f"  FAIL at trial {t}: {clauses}")
    print(f"\n== RESULT: {'ALL OK' if allok else 'MISMATCHES FOUND'} ==")
    if peel_fails:
        print(f"deterministic-peeling failures ({len(peel_fails)}) — expected "
              "under NP-hardness; first witness:")
        cl, V, pb = peel_fails[0]
        print(f"  clauses={cl} V={V} peel={pb}")
    else:
        print("deterministic peeling agreed everywhere (no confluence "
              "violation found yet)")


if __name__ == "__main__":
    main()
