"""exp10: the handcrafted P3-stress configuration.

R_test (11 colours):  E* road e3->e2->e1->x with side split e1->s;
entries f1->x, h1->x;  corridor x->y (M=1);  exits y->a1->a2, y->b1->b2.
Unique spine (x,y).

Tokens: w* = [e3,e2,e1,x,y,b1]   (E*-road, behind)
        d  = [e2,e1,s]           (side-diverger relay)
        u1 = [e1,x,y,a1]         (E*-front crosser, exit a)
        u2 = [e1,x,y,b1]         (E*-front crosser, exit b)
        v1 = [f1,x,y,a1,a2]      (crosser, exit a, deeper than u1)
        v2 = [h1,x,y,b1,b2]      (crosser, exit b, deeper than u2)
G-edges: {w*,d},{d,u1},{d,u2},{v1,u1},{v2,u2},{v1,v2}(FREE).

Claims tested:
  1. instance proper, PR, no dead edge, Pi_bg ACYCLIC, exact/brute = YES
     (bg-completeness holds);
  2. T(v1),T(v2) are both Pi_bg-ancestors of Dep(w*) while Dep(v1),Dep(v2)
     are not => "complete w* first" is infeasible even though Dep(w*) is
     minimal among departures (no other Dep in its ancestor set);
  3. peel_solve under all vertex permutations: does the tau-min rule ever
     pick w* and crash (PeelFail)?
"""
from __future__ import annotations

from itertools import permutations

from experiments.exp09_peeling import PeelFail, peel_solve
from tools.orient import OrientInstance, brute_orient, spines
from tools.recolor import Instance, Recolorability, exact_reachable

# colours
e3, e2, e1, s, f1, h1, x, y, a1, a2, b1 = range(11)
b2 = 11
R = Recolorability(13, [
    (e3, e2), (e2, e1), (e1, x), (e1, s), (f1, x), (h1, x),
    (x, y), (y, a1), (a1, a2), (y, b1), (b1, b2),
])

PATHS = {
    "w*": (e3, b1), "d": (e2, s), "u1": (e1, a1), "u2": (e1, b1),
    "v1": (f1, a2), "v2": (h1, b2),
}
NAMES = ["w*", "d", "u1", "u2", "v1", "v2"]
EDGES_N = [("w*", "d"), ("d", "u1"), ("d", "u2"), ("v1", "u1"),
           ("v2", "u2"), ("v1", "v2")]


def build(order):
    idx = {nm: i for i, nm in enumerate(order)}
    edges = [(idx[a], idx[b]) for a, b in EDGES_N]
    alpha = [PATHS[nm][0] for nm in order]
    beta = [PATHS[nm][1] for nm in order]
    return Instance(len(order), edges, alpha, beta, R), idx


def main():
    print("spines:", spines(R))
    inst, idx = build(NAMES)
    oi = OrientInstance(inst)
    assert oi.pr_ok
    print("conflicts:")
    forced = {}
    for k, c in enumerate(oi.conflicts):
        st = oi.status(c)
        u, v, i, j, m = c
        print(f"  ({NAMES[u]},{NAMES[v]}) block m={m} -> {st}")
        a, b = oi.usable(c)
        if st == "forced":
            forced[k] = "u" if a else "v"
        if st == "dead":
            print("  DEAD -> config broken")
            return
    bg_ok = oi.pi_acyclic_partial(forced)
    ex = exact_reachable(inst)
    br = brute_orient(inst)
    print(f"Pi_bg acyclic={bg_ok}  exact={ex}  brute={br}  "
          f"bg-completeness {'OK' if (bg_ok and ex) or (not bg_ok and not ex) else 'VIOLATED!!'}")

    # ancestor analysis of Dep(w*)
    offset, tot, adj, indeg = oi._pi_graph(forced)
    radj = [[] for _ in range(tot)]
    for a in range(tot):
        for b2_ in adj[a]:
            radj[b2_].append(a)

    def ev(nm, p):
        return offset[idx[nm]] + p

    P = oi.P
    posy = {nm: P[idx[nm]].index(y) for nm in NAMES if y in P[idx[nm]]}
    dep = {nm: ev(nm, posy[nm] + 1) for nm in posy
           if posy[nm] + 1 <= oi.L(idx[nm])}
    target = dep["w*"]
    S = {target}
    stack = [target]
    while stack:
        q = stack.pop()
        for f in radj[q]:
            if f not in S:
                S.add(f)
                stack.append(f)
    for nm in NAMES:
        if nm in posy:
            t_in = ev(nm, posy[nm]) in S
            d_in = dep.get(nm) in S if nm in dep else None
            print(f"  {nm}: T in S: {t_in}   Dep in S: {d_in}")
    # 3. permutation stress on peel_solve
    fails = 0
    runs = 0
    for perm in permutations(NAMES):
        inst2, _ = build(list(perm))
        runs += 1
        try:
            pv = peel_solve(inst2, spines(R)[0])
            if pv != ex:
                print("  VERDICT MISMATCH under order", perm)
                fails += 1
        except PeelFail as exn:
            print("  PEELFAIL under order", perm, ":", exn)
            fails += 1
            if fails > 4:
                break
    print(f"permutation stress: {runs} orders, failures={fails}")


if __name__ == "__main__":
    main()
