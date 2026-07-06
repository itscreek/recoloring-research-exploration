"""exp22: redesigned saddle (M=0) half-gadget — does M=0 fall too?

exp21's halves (entered at Dep(src)) self-block in Pi_bg.  v3 design: enter
at A(flw) — reachable ONLY via the pair's own hop Dep(ldr)->A(flw) — and
route through a DIVERGER relay on flw's entry road, skipping Dep(flw):

  half(flw => dst):
    A(flw) -> (g@road0)            [road-handoff; g diverger behind flw]
           -> (g@side0) -> (m@road0)   [g leads m, deeper road-mate]
           -> A(m) -> Dep(m) -> (m@Xd1)
           -> (z@Xd0) -> (z@Xd1) -> Dep(dst)   [entrant z on dst's road]

  3 fresh tokens per half (g, m, z); all pairs forced; interior entered only
  at A(flw); the endpoint Dep(dst) is a dead end for further composition
  (halves keyed on dst-as-follower start at A(dst), unreachable from
  Dep(dst)).

Pair-side entry roads: length 3 (flw at road0, g at road1, m at road2) with
a depth-0 side split.  If T1-T4 pass, the entire NP-hardness reduction
transplants to M=0 and the Saddle-BG conjecture (results08) is dead.

usage: exp22_saddle_traps_v2.py
"""
from __future__ import annotations

from itertools import product
from typing import Tuple

from experiments.exp03_candidates import solve_2sat
from tools.gadgets import Builder
from tools.orient import OrientInstance, brute_orient, spines
from tools.peel import PeelState, peel_solve


class SaddleV3(Builder):
    """Shared-road saddle builder with diverger-routed halves."""

    def __init__(self):
        self.names = []
        self.arcs = []
        self.x = self._col("c")
        self.y = self.x
        self.tok_alpha, self.tok_beta, self.tok_name = [], [], []
        self.edges = []
        self.exit_road = {}
        self.entry = {}                      # token -> (road cells, side col)
        self.pairs = []
        self.halves = []
        self.E1 = self._entry_road("e1", 3)  # [0]=adj c, [1], [2]
        self.s1 = self._col("s1")
        self._arc(self.E1[0], self.s1)
        self.E2 = self._entry_road("e2", 3)
        self.s2 = self._col("s2")
        self._arc(self.E2[0], self.s2)
        self.X1 = self._exit_road("X1", 4)
        self.X2 = self._exit_road("X2", 4)
        self.cz = {}
        for tag, xr in (("cz1", self.X1), ("cz2", self.X2)):
            cc = self._col(tag)
            self._arc(cc, xr[0])
            self.cz[id(xr)] = cc

    def free_pair(self, nm: str) -> Tuple[int, int]:
        a = self._token(f"{nm}a", self.E1[0], self.X1[1])
        b = self._token(f"{nm}b", self.E2[0], self.X2[1])
        self.exit_road[a], self.exit_road[b] = self.X1, self.X2
        self.entry[a] = (self.E1, self.s1)
        self.entry[b] = (self.E2, self.s2)
        self._edge(a, b)
        self.pairs.append((a, b))
        return a, b

    def half(self, flw: int, dst: int) -> None:
        k = len(self.halves)
        self.halves.append((flw, dst))
        road, side = self.entry[flw]
        Xd = self.exit_road[dst]
        g = self._token(f"g{k}", road[1], side)
        m = self._token(f"m{k}", road[2], Xd[3])
        z = self._token(f"z{k}", self.cz[id(Xd)], Xd[2])
        self._edge(flw, g)
        self._edge(g, m)
        self._edge(m, z)
        self._edge(z, dst)


def combos(B, inst):
    oi = OrientInstance(inst)
    base, free_idx = {}, {}
    for k, c in enumerate(oi.conflicts):
        u, v, *_ = c
        a, b = oi.usable(c)
        if a and b:
            free_idx[frozenset((u, v))] = k
        else:
            assert a or b, ("DEAD", B.tok_name[u], B.tok_name[v])
            base[k] = "u" if a else "v"
    extra = set(free_idx) - {frozenset(p) for p in B.pairs}
    assert not extra, ("unexpected free pairs",
                       [(B.tok_name[a], B.tok_name[b]) for s in extra
                        for a, b in [tuple(s)]])
    keys = [(free_idx[frozenset(p)], oi.conflicts[
        free_idx[frozenset(p)]][0] == p[0]) for p in B.pairs]
    feas = []
    for assign in product((False, True), repeat=len(B.pairs)):
        ch = dict(base)
        for (kk, afirst), val in zip(keys, assign):
            ch[kk] = "u" if (afirst == val) else "v"
        if oi.pi_acyclic(ch):
            feas.append(assign)
    return feas


def run():
    B = SaddleV3()
    a, b = B.free_pair("u")
    B.half(b, a)                      # forbid a-leads (cycle needs hop into b)
    inst, R = B.build()
    st = PeelState(inst, spines(R)[0])
    feas = combos(B, inst)
    print(f"T1 unary: n={inst.n} k={R.k} bg={st.bg_acyclic} "
          f"feasible={feas} brute={brute_orient(inst)}")

    B = SaddleV3()
    a, b = B.free_pair("u")
    B.half(b, a)
    B.half(a, b)
    inst, R = B.build()
    st = PeelState(inst, spines(R)[0])
    feas = combos(B, inst)
    bo = brute_orient(inst)
    print(f"T2 saddle-H v3: n={inst.n} bg={st.bg_acyclic} dead={st.dead} "
          f"feasible={feas} brute={bo} "
          f"peel={peel_solve(inst, spines(R)[0])}")
    if st.pr_ok and not st.dead and st.bg_acyclic and bo is False:
        print("   *** BG-completeness REFUTED at M=0 (saddle-spined) ***")

    B = SaddleV3()
    P = [B.free_pair(nm) for nm in ("u", "v", "w")]
    for i in range(3):
        B.half(P[i][1], P[(i + 1) % 3][0])
    inst, R = B.build()
    st = PeelState(inst, spines(R)[0])
    feas = combos(B, inst)
    blocked = [f for f in product((False, True), repeat=3) if f not in feas]
    print(f"T3 ternary: n={inst.n} bg={st.bg_acyclic} blocked={blocked} "
          f"brute={brute_orient(inst)}")

    B = SaddleV3()
    P = [B.free_pair(nm) for nm in ("u", "v", "w")]
    for eps in product((0, 1), repeat=3):
        hops = [(p, q) if e else (q, p) for (p, q), e in zip(P, eps)]
        for i in range(3):
            B.half(hops[i][1], hops[(i + 1) % 3][0])
    inst, R = B.build()
    st = PeelState(inst, spines(R)[0])
    feas = combos(B, inst)
    bo = brute_orient(inst)
    t2, _, resid = solve_2sat(inst)
    print(f"T4 all-8: n={inst.n} bg={st.bg_acyclic} feasible={len(feas)} "
          f"brute={bo} 2SAT={t2}(resid={resid})")
    if bo is False and t2 == "Yes":
        print("   *** 2-SAT fooled at M=0 — saddle NP-hardness machinery "
              "complete; Saddle-BG conjecture is DEAD ***")


if __name__ == "__main__":
    run()
