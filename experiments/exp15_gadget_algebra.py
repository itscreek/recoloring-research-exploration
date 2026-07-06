"""exp15: verify the gadget algebra (tools/gadgets.py) piece by piece.

V1  pair + two unary traps  == the minimal H (10 tokens): both combos
    blocked, bg acyclic, no safe pick, brute=No  (+ exact on request).
V2  binary trap between two disjoint pairs: exactly 1/4 combos blocked, Yes.
V3  eq-link: exactly the 2 disagreeing combos blocked; xor-link: agreeing.
V4  triangle alone: exactly the 2 cyclic combos blocked (of 8), Yes.
V5  **H2**: triangle + aux pair X + eq(X,P12), eq(X,P23), eq(X,P31):
    binary layer forces all three triangle orientations equal, triangle
    forbids exactly those -> truth No while closure+2-SAT sees a consistent
    binary system -> 2-SAT FOOLED (if so, pairwise reasoning is dead too).

usage: exp15_gadget_algebra.py [--exact]
"""
from __future__ import annotations

import sys

from experiments.exp03_candidates import solve_2sat
from tools.gadgets import Builder
from tools.orient import brute_orient, spines
from tools.peel import PeelState
from tools.recolor import exact_reachable

EXACT = "--exact" in sys.argv


def hdr(nm):
    print(f"\n=== {nm} ===")


def v1():
    hdr("V1: minimal H via two unary traps")
    B = Builder()
    a, b = B.free_pair("u")
    B.block_unary(a, b)          # forbid a>b
    B.block_unary(b, a)          # forbid b>a
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    print(f"n={inst.n} k={R.k}  feasible={feas}  blocked={blocked}")
    assert feas == []
    st = PeelState(inst, spines(R)[0])
    assert st.invariants_ok, st.invariant_report()
    assert brute_orient(inst) is False
    from tools.peel import peel_solve
    pv = peel_solve(inst, spines(R)[0])
    assert pv is False, "peeling must answer No"
    print(f"V1 OK: bg-invariants hold yet brute=No (BG refuted, {inst.n} "
          f"tokens); initial safe picks={[B.tok_name[v] for v in st.safe_picks()]}; "
          f"peel_solve correctly returns No")
    if EXACT:
        assert exact_reachable(inst) is False
        print("   exact=No confirmed")


def v2():
    hdr("V2: one binary trap between disjoint pairs")
    B = Builder()
    P = B.free_pair("u")
    Q = B.free_pair("v")
    B.block_binary((P[0], P[1]), (Q[0], Q[1]))   # forbid ua>ub & va>vb
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    print(f"n={inst.n} k={R.k}  blocked={blocked}")
    assert len(blocked) == 1 and len(feas) == 3
    assert blocked[0] == ("ua>ub", "va>vb")
    assert brute_orient(inst) is True
    print("V2 OK: exactly the intended combo blocked; instance Yes")
    if EXACT:
        assert exact_reachable(inst) is True
        print("   exact=Yes confirmed")


def v3():
    hdr("V3: eq / xor links")
    for flip in (False, True):
        B = Builder()
        P = B.free_pair("u")
        Q = B.free_pair("v")
        B.link_eq(P, Q, flip=flip)
        inst, R = B.build()
        feas, blocked = B.combo_report(inst)
        agree = [c for c in feas + blocked
                 if (c[0] == "ua>ub") == (c[1] == "va>vb")]
        expect_blocked = ([c for c in agree] if flip else
                          [c for c in feas + blocked if c not in agree])
        assert sorted(blocked) == sorted(expect_blocked), (flip, blocked)
        assert brute_orient(inst) is True
        print(f"  {'xor' if flip else 'eq '}: n={inst.n} blocked={blocked}  OK")


def v4():
    hdr("V4: bare triangle")
    B = Builder()
    B.triangle("C")
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    print(f"n={inst.n} k={R.k}  blocked={blocked}")
    assert len(blocked) == 2 and len(feas) == 6, blocked
    for c in blocked:   # the two cyclic orientations
        assert len({t.split(">")[0] for t in c}) == 3
    assert brute_orient(inst) is True
    print("V4 OK: exactly the two cyclic combos blocked; instance Yes")
    if EXACT:
        assert exact_reachable(inst) is True
        print("   exact=Yes confirmed")


def v5():
    hdr("V5: H2 = triangle + X + three eq-links (the 2-SAT killer)")
    B = Builder()
    c1, c2, c3 = B.triangle("C")
    X = B.free_pair("x")
    # pairs list order: (c1,c2),(c2,c3),(c3,c1),X
    B.link_eq(X, (c1, c2))
    B.link_eq(X, (c2, c3))
    B.link_eq(X, (c3, c1))
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    print(f"n={inst.n} k={R.k}  #free={len(B.pairs)}  "
          f"feasible={len(feas)} blocked={len(blocked)}")
    for f in feas:
        print("   FEASIBLE:", f)
    bo = brute_orient(inst)
    t2, extra, resid = solve_2sat(inst)
    print(f"brute={bo}   closure+2SAT={t2} (resid={resid})")
    if not bo and t2 == "Yes":
        print("*** H2 CONFIRMED: truth No, closure+2-SAT says Yes — "
              "pairwise reasoning is incomplete for single-short-spine ***")
    return bo, t2


def main():
    v1()
    v2()
    v3()
    v4()
    v5()


if __name__ == "__main__":
    main()
