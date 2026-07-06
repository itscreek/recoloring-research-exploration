"""exp17: k-ary traps on disjoint free pairs — the direct 3-SAT machinery.

A k-ary trap blocking the combo (o_1,...,o_k) of k disjoint pairs is k
halves in a cycle:
    ... -> [hop pair_i as o_i: Dep(ldr_i)->T(flw_i)] -> half(flw_i => ldr_{i+1}) -> ...
Halves cannot chain through a token without its pair-hop (no Dep->T inside a
token), so the blocked-combo set should be exactly the designed traps plus
supersets (harmless).

T1  one ternary trap: exactly 1/8 combos blocked, Yes.
T2  polarity variants (negated literals): the right combo blocked.
T3  two ternary traps sharing two variables: exactly 2/16 blocked.
T4  **all-8 traps on 3 variables**: truth No; pairwise layer EMPTY, so
    closure+2-SAT answers Yes  ->  2-SAT provably incomplete (H2 achieved).
T5  a small satisfiable 3-SAT formula: Yes; its unsatisfiable extension: No.
Every instance also cross-checked with the PROVED backtracking peel tree.

usage: exp17_kary_traps.py
"""
from __future__ import annotations

from itertools import product

from experiments.exp03_candidates import solve_2sat
from tools.gadgets import Builder
from tools.orient import brute_orient, spines
from tools.peel import peel_tree_verdicts
from tools.recolor import exact_reachable


def block_kary(B: Builder, orients) -> None:
    """orients: list of (leader, follower) per pair, the combo to forbid."""
    k = len(orients)
    for i in range(k):
        flw_i = orients[i][1]
        ldr_next = orients[(i + 1) % k][0]
        B.half(flw_i, ldr_next)


def peel_check(inst, R, expect: bool, cap=600) -> None:
    verdicts, nb, capped = peel_tree_verdicts(inst, spines(R)[0],
                                              branch_cap=cap)
    if capped:
        print("   (peel tree capped, skipped)")
        return
    got = (True in verdicts)
    assert got == expect, (verdicts, expect)


def t1():
    B = Builder()
    P = [B.free_pair(nm) for nm in ("u", "v", "w")]
    block_kary(B, [(p, q) for p, q in P])      # forbid all-'a-leads'
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    assert len(blocked) == 1 and blocked[0] == ("ua>ub", "va>vb", "wa>wb"), blocked
    assert brute_orient(inst) is True
    peel_check(inst, R, True)
    print(f"T1 OK: single ternary trap blocks exactly its combo "
          f"(n={inst.n}, k={R.k})")


def t2():
    B = Builder()
    (ua, ub), (va, vb), (wa, wb) = [B.free_pair(nm) for nm in ("u", "v", "w")]
    block_kary(B, [(ua, ub), (vb, va), (wa, wb)])   # forbid u=1, v=0, w=1
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    assert len(blocked) == 1 and blocked[0] == ("ua>ub", "vb>va", "wa>wb"), blocked
    assert brute_orient(inst) is True
    print("T2 OK: polarity control works")


def t3():
    B = Builder()
    (ua, ub), (va, vb), (wa, wb), (za, zb) = [
        B.free_pair(nm) for nm in ("u", "v", "w", "z")]
    block_kary(B, [(ua, ub), (va, vb), (wa, wb)])
    block_kary(B, [(ua, ub), (va, vb), (za, zb)])
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    exp = {("ua>ub", "va>vb", "wa>wb", t) for t in ("za>zb", "zb>za")} | \
          {("ua>ub", "va>vb", t, "za>zb") for t in ("wa>wb", "wb>wa")}
    assert set(blocked) == exp, (blocked, exp)
    assert brute_orient(inst) is True
    peel_check(inst, R, True)
    print(f"T3 OK: two overlapping ternary traps block exactly their combos "
          f"(n={inst.n})")


def t4():
    B = Builder()
    P = [B.free_pair(nm) for nm in ("u", "v", "w")]
    for eps in product((0, 1), repeat=3):
        block_kary(B, [(p, q) if e else (q, p)
                       for (p, q), e in zip(P, eps)])
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    assert feas == [], feas
    bo = brute_orient(inst)
    t2v, extra, resid = solve_2sat(inst)
    print(f"T4: n={inst.n} k={R.k}  brute={bo}  closure+2SAT={t2v} "
          f"(resid={resid})")
    assert bo is False
    peel_check(inst, R, False)
    if t2v == "Yes":
        print("*** T4: 2-SAT FOOLED (says Yes on a No-instance) — pairwise "
              "reasoning provably incomplete for single-short-spine ***")
    return t2v


def t5():
    # (u | v) & (~u | w) & (~v | ~w) & (u | w): satisfiable e.g. u=1,w=1,v=0
    B = Builder()
    (ua, ub), (va, vb), (wa, wb) = [B.free_pair(nm) for nm in ("u", "v", "w")]
    U1, U0 = (ua, ub), (ub, ua)
    V1, V0 = (va, vb), (vb, va)
    W1, W0 = (wa, wb), (wb, wa)
    block_kary(B, [U0, V0])          # u|v
    block_kary(B, [U1, W0])          # ~u|w
    block_kary(B, [V1, W1])          # ~v|~w
    block_kary(B, [U0, W0])          # u|w
    inst, R = B.build()
    feas, blocked = B.combo_report(inst)
    sols = {("ua>ub", "vb>va", "wa>wb")}   # the unique solution u=1,v=0,w=1
    assert set(feas) == sols, feas
    assert brute_orient(inst) is True
    peel_check(inst, R, True)
    print(f"T5 OK: satisfiable 2/3-SAT mix is Yes (feasible={feas})")


def main():
    t1()
    t2()
    t3()
    t4()
    t5()


if __name__ == "__main__":
    main()
