"""The candidate 8-token H on others_215 (plug-relay + half)."""
from itertools import product
from tools.orient import load_dot, spines, OrientInstance, brute_orient
from tools.peel import PeelState
from tools.recolor import Instance, exact_reachable

R = load_dot("data/n12_none/others/others_215.dot")
toks = {"u": (1, 0), "v": (5, 2), "pl": (1, 11), "d1": (10, 7),
        "m1": (4, 3), "z1": (6, 9), "g2": (10, 7), "mp": (4, 8)}
order = list(toks); idx = {n: i for i, n in enumerate(order)}
E = [("u","v"), ("v","pl"), ("pl","d1"), ("d1","m1"), ("m1","z1"), ("z1","u"),
     ("u","g2"), ("g2","mp"), ("mp","v")]
inst = Instance(8, [(idx[a], idx[b]) for a, b in E],
                [toks[n][0] for n in order], [toks[n][1] for n in order], R)
assert inst.is_proper(inst.alpha) and inst.is_proper(inst.beta)
st = PeelState(inst, spines(R)[0])
oi = OrientInstance(inst)
print("invariants:", st.invariant_report(), " #free:", len(st.free))
for k, c in enumerate(oi.conflicts):
    a, b = oi.usable(c)
    print(f"  ({order[c[0]]},{order[c[1]]}): {oi.status(c)}")
base = {k: ("u" if oi.usable(c)[0] else "v")
        for k, c in enumerate(oi.conflicts)
        if oi.usable(c)[0] != oi.usable(c)[1]}
freek = [k for k, c in enumerate(oi.conflicts)
         if oi.usable(c) == (True, True)]
assert len(freek) == 1
for o, tag in (("u", "u-leads"), ("v", "v-leads")):
    ch = dict(base); ch[freek[0]] = o
    cu = oi.conflicts[freek[0]][0]
    who = order[cu] if o == "u" else order[oi.conflicts[freek[0]][1]]
    print(f"  orientation {who}-leads: feasible={oi.pi_acyclic(ch)}")
bo = brute_orient(inst)
print("brute:", bo)
ex = exact_reachable(inst)
print("exact_reachable:", ex)
if st.invariants_ok and not bo:
    print("\n*** BG-COMPLETENESS REFUTED ON others_215 (n=12 satisfies-none"
          " exemplar), 8 tokens ***")
