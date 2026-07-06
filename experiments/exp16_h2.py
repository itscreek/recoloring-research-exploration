"""exp16: H2 — fooling closure+2-SAT on a single-short-spine multitree.

Construction (v3): triangle {C1,C2,C3} (pairs P12,P23,P31, orientations
o12,o23,o31 with oij := Ci leads Cj) + aux pairs X, Y + equality chain
    P12 == X == P23 == Y == P31          (4 eq-links, 16 half-traps)
The binary layer forces o12 = x = o23 = y = o31; the triangle natively
forbids exactly the two all-equal (cyclic) combos.  Hence:
    truth = No,   while every pairwise constraint system is satisfiable
    (all-equal), so closure+2-SAT should answer Yes  ->  FOOLED.

Composites at hubs/corners were hand-analyzed: 2-link hubs reproduce only
intended binary clauses; corner composites are ternary = the triangle
constraint itself (implied).  combo_report verifies the exact blocked set.

usage: exp16_h2.py [--exact]
"""
from __future__ import annotations

import sys
from itertools import product

from experiments.exp03_candidates import solve_2sat, solve_topo
from tools.gadgets import Builder
from tools.orient import brute_orient, spines
from tools.peel import PeelState, peel_solve
from tools.recolor import exact_reachable


def main():
    B = Builder()
    c1, c2, c3 = B.triangle("C")
    X = B.free_pair("x")
    Y = B.free_pair("y")
    P12, P23, P31 = (c1, c2), (c2, c3), (c3, c1)
    B.link_eq(P12, X)
    B.link_eq(X, P23)
    B.link_eq(P23, Y)
    B.link_eq(Y, P31)
    inst, R = B.build()
    print(f"n={inst.n} tokens, k={R.k} colours, {len(B.pairs)} free pairs, "
          f"{len(B.halves)} half-traps")
    sp = spines(R)
    st = PeelState(inst, sp[0])
    print("invariants:", st.invariant_report(), " #free:", len(st.free))

    feas, blocked = B.combo_report(inst)
    print(f"combos: feasible={len(feas)} blocked={len(blocked)}")
    for f in feas:
        print("  FEASIBLE:", f)

    # expected: the binary layer alone admits exactly the 2 all-equal combos,
    # and those are killed by the triangle -> feasible == 0
    bo = brute_orient(inst)
    t2, extra, resid = solve_2sat(inst)
    tp = solve_topo(inst)
    pv = peel_solve(inst, sp[0])
    print(f"brute={bo}  closure2SAT={t2}(resid={resid})  topo={tp}  "
          f"safe-peeling={pv}")
    if bo is False and t2 == "Yes":
        print("\n*** H2 CONFIRMED: closure+2-SAT answers Yes on a No-instance "
              "— pairwise reasoning is incomplete for single-short-spine ***")
    if bo is False and pv is False:
        print("safe-peeling correct on H2")
    if "--exact" in sys.argv:
        ex = exact_reachable(inst)
        print("exact:", ex)
        assert ex == bo


if __name__ == "__main__":
    main()
