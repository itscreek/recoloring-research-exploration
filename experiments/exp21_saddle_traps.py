"""exp21: saddle (M=0) trap variants — self-blocking (results08).

Saddle halves run Dep(src)~>Dep(dst) and compose INSIDE Pi_bg, so polarity-
mixed trap systems are bg-cyclic (the bg-check answers them correctly): the
NP-hardness machinery does not extend to M=0 this way.  Evidence for the
Saddle-BG conjecture.
"""
"""Saddle (M=0) variant of the SharedBuilder: does the trap algebra survive?"""
from itertools import product
from typing import Tuple
from tools.gadgets import Builder
from tools.recolor import Instance, Recolorability
from tools.orient import OrientInstance, brute_orient, spines


class SaddleShared(Builder):
    def __init__(self):
        # replicate Builder.__init__ but with a saddle corridor (x == y == c)
        self.names = []
        self.arcs = []
        self.x = self._col("c")
        self.y = self.x                      # saddle
        self.tok_alpha, self.tok_beta, self.tok_name = [], [], []
        self.edges = []
        self.exit_road = {}
        self.pairs = []
        self.halves = []
        self.e1 = self._entry_road("e1", 1)
        self.e2 = self._entry_road("e2", 1)
        self.relay = self._entry_road("r", 3)
        self.s0 = self._col("s0")
        self._arc(self.relay[0], self.s0)
        self.X1 = self._exit_road("X1", 4)
        self.X2 = self._exit_road("X2", 4)
        self.cz = {}
        for tag, xr in (("cz1", self.X1), ("cz2", self.X2)):
            cc = self._col(tag)
            self._arc(cc, xr[0])
            self.cz[id(xr)] = cc

    def free_pair(self, nm: str) -> Tuple[int, int]:
        a = self._token(f"{nm}a", self.e1[0], self.X1[1])
        b = self._token(f"{nm}b", self.e2[0], self.X2[1])
        self.exit_road[a] = self.X1
        self.exit_road[b] = self.X2
        self._edge(a, b)
        self.pairs.append((a, b))
        return a, b

    def half(self, src: int, dst: int) -> None:
        k = len(self.halves)
        self.halves.append((src, dst))
        r = self.relay
        src_x = self.exit_road[src]
        dst_x = self.exit_road[dst]
        f = self._token(f"f{k}", r[0], src_x[0])
        d = self._token(f"d{k}", r[1], self.s0)
        q = self._token(f"q{k}", r[2], dst_x[3])
        z = self._token(f"z{k}", self.cz[id(dst_x)], dst_x[2])
        self._edge(src, f)
        self._edge(f, d)
        self._edge(d, q)
        self._edge(q, z)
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
            assert a or b, ("dead", B.tok_name[u], B.tok_name[v])
            base[k] = "u" if a else "v"
    assert set(free_idx) == {frozenset(p) for p in B.pairs}, "free set differs"
    keys = [(free_idx[frozenset(p)], OrientInstance(inst).conflicts[
        free_idx[frozenset(p)]][0] == p[0]) for p in B.pairs]
    feas = []
    for assign in product((False, True), repeat=len(B.pairs)):
        ch = dict(base)
        for (k, afirst), val in zip(keys, assign):
            ch[k] = "u" if (afirst == val) else "v"
        if oi.pi_acyclic(ch):
            feas.append(assign)
    return feas


print("k =", end=" ")
B = SaddleShared()
print(len(B.names), " spines:", spines(Recolorability(len(B.names), B.arcs)))

# V1-saddle: unary traps both ways => H-saddle?
B = SaddleShared()
a, b = B.free_pair("u")
B.half(b, a)     # block a-leads
B.half(a, b)     # block b-leads
inst, R = B.build()
feas = combos(B, inst)
print(f"saddle-H: n={inst.n} feasible={feas}  brute={brute_orient(inst)}")

# ternary trap exactness
B = SaddleShared()
P = [B.free_pair(nm) for nm in ("u", "v", "w")]
for i in range(3):
    B.half(P[i][1], P[(i + 1) % 3][0])
inst, R = B.build()
feas = combos(B, inst)
blocked = [f for f in product((False, True), repeat=3) if f not in feas]
print(f"saddle ternary: n={inst.n} blocked={blocked} brute={brute_orient(inst)}")

# all-8 (2-SAT fooling analogue)
B = SaddleShared()
P = [B.free_pair(nm) for nm in ("u", "v", "w")]
for eps in product((0, 1), repeat=3):
    hops = [(p, q) if e else (q, p) for (p, q), e in zip(P, eps)]
    for i in range(3):
        B.half(hops[i][1], hops[(i + 1) % 3][0])
inst, R = B.build()
feas = combos(B, inst)
print(f"saddle all-8: n={inst.n} feasible={len(feas)} brute={brute_orient(inst)}")

# BG-invariants + peel trace on saddle-H
from tools.peel import PeelState, peel_solve
B = SaddleShared()
a, b = B.free_pair("u")
B.half(b, a); B.half(a, b)
inst, R = B.build()
st = PeelState(inst, spines(R)[0])
print("saddle-H invariants:", st.invariant_report(),
      " safe picks:", [B.tok_name[v] for v in st.safe_picks()],
      " dep-minimal:", [B.tok_name[v] for v in st.dep_minimal()])
print("peel_solve:", peel_solve(inst, spines(R)[0]))
# trace: peel until an invariant breaks (L2-violation witness for saddles)
cur, step = inst, 0
while True:
    st = PeelState(cur, spines(R)[0])
    if not st.invariants_ok:
        print(f"  step {step}: invariants fail: {st.invariant_report()}"
              + ("  (initial state: bg-check catches the trap system)"
                 if step == 0 else "  (L2-saddle violation witness!!)"))
        break
    if not st.free:
        print(f"  step {step}: no free edges left, bg={st.bg_acyclic}")
        break
    picks = st.safe_picks()
    if not picks:
        print(f"  step {step}: no safe pick (L1-saddle would be violated?!)")
        break
    w = picks[0]
    print(f"  step {step}: peel {B.tok_name[w]} "
          f"(safe of {[B.tok_name[v] for v in picks]})")
    cur = st.peel(w)
    step += 1
