"""exp14: the H counterexample — BG-completeness is FALSE (results05).

Minimized 14-token single-short-spine instance with PR + no-dead + Pi_bg
acyclic, yet No.  Mechanism: two strander clusters (p2, p2') make every
Dep-minimal visitor unsafe; each orientation of the unique free pair
{u1, u1'} closes a Pi-cycle through one cluster's relay.

Run as a REGRESSION: any proposed characterization or algorithm for
short-spined multitrees must answer No here.
    usage: exp14_h_config.py [--exact]   (--exact also runs the BFS solver)
"""
from __future__ import annotations

import sys

from tools.orient import brute_orient, spines
from tools.peel import PeelState
from tools.recolor import Instance, Recolorability, exact_reachable

NAMES = ["x", "y", "f1_0", "f2_0",
         "f3_0", "f3_1", "f3_2", "f3_3", "s3_0",
         "f4_0", "f4_1", "f4_2", "f4_3", "s4_0",
         "a0", "a1", "a2", "a3", "b0", "b1", "b2", "b3", "c0",
         "ca_0", "cb_0"]
C = {nm: i for i, nm in enumerate(NAMES)}


def build_H():
    def c(nm):
        return C[nm]

    arcs = []

    def arc(a, b):
        arcs.append((c(a), c(b)))

    arc("f1_0", "x"); arc("f2_0", "x")
    arc("f3_3", "f3_2"); arc("f3_2", "f3_1"); arc("f3_1", "f3_0")
    arc("f3_0", "x"); arc("f3_0", "s3_0")
    arc("f4_3", "f4_2"); arc("f4_2", "f4_1"); arc("f4_1", "f4_0")
    arc("f4_0", "x"); arc("f4_0", "s4_0")
    arc("x", "y")
    arc("y", "a0"); arc("a0", "a1"); arc("a1", "a2"); arc("a2", "a3")
    arc("y", "b0"); arc("b0", "b1"); arc("b1", "b2"); arc("b2", "b3")
    arc("y", "c0")
    arc("ca_0", "a0"); arc("cb_0", "b0")
    R = Recolorability(len(NAMES), arcs)

    toks = {
        "u1": ("f1_0", "a1"), "u1p": ("f2_0", "b1"),
        "za": ("ca_0", "a2"), "zb": ("cb_0", "b2"),
        "f3s": ("f3_0", "a0"), "f3t": ("f3_0", "b0"),
        "d3": ("f3_1", "s3_0"), "p2": ("f3_2", "c0"), "u2": ("f3_3", "a3"),
        "f4s": ("f4_0", "a0"), "f4t": ("f4_0", "b0"),
        "d4": ("f4_1", "s4_0"), "p2p": ("f4_2", "c0"), "u2p": ("f4_3", "b3"),
    }
    order = list(toks)
    idx = {nm: i for i, nm in enumerate(order)}
    E = [("u1", "u1p"),
         ("u1", "za"), ("za", "u2"), ("u1p", "zb"), ("zb", "u2p"),
         ("p2", "d3"), ("d3", "f3s"), ("d3", "f3t"),
         ("u1", "f3s"), ("u1p", "f3t"), ("p2", "u2"),
         ("p2p", "d4"), ("d4", "f4s"), ("d4", "f4t"),
         ("u1", "f4s"), ("u1p", "f4t"), ("p2p", "u2p")]
    edges = [(idx[a], idx[b]) for a, b in E]
    alpha = [c(toks[nm][0]) for nm in order]
    beta = [c(toks[nm][1]) for nm in order]
    return Instance(len(order), edges, alpha, beta, R), order, idx


def main():
    inst, order, idx = build_H()
    R = inst.R
    sp = spines(R)
    assert sp == [(C["x"], C["y"])], sp
    assert inst.is_proper(inst.alpha) and inst.is_proper(inst.beta)
    st = PeelState(inst, sp[0])
    assert st.pr_ok and not st.dead and st.bg_acyclic, st.invariant_report()
    assert len(st.free) == 1
    dm = st.dep_minimal()
    assert sorted(order[v] for v in dm) == ["p2", "p2p"], dm
    assert st.safe_picks() == []
    assert brute_orient(inst) is False
    print("H regression OK: invariants hold, no safe pick, brute=No "
          "(BG-completeness counterexample reproduced)")
    if "--exact" in sys.argv:
        assert exact_reachable(inst) is False
        print("exact_reachable=No confirmed")


if __name__ == "__main__":
    main()
