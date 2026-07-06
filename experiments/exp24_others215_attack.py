"""exp24: can BG-completeness be broken ON others_215/217 (n=12 exemplars)?

others_215 hosts both conditional-segment polarities:
  1-segments (a>b hops): halves A(b) -> g=(10->7) -> m=(4->x) -> targets;
  0-segments (b>a hops): chain-routes A(a) -> Dep(a) -> exit-queue relays,
    with cross-road jumps via c-handoffs Dep(v=(1->0)) -> A(w=(4->x))
    and leak-free 0-road targets via z=(6->x).
Crossing relays leak unconditional Dep->A arcs (their blocks contain c), so
whether a FULL system (all combos of some pair set blocked, Pi_bg acyclic)
exists is a delicate global question.

Search: (i) hand-designed seed systems + random mutations; (ii) role-guided
random sweeps (tokens from the {5,1,10,4,6,2,...}-start vocabulary, G from
conflict-preferential wiring).  A hit = instance with PR + proper + no-dead
+ Pi_bg acyclic + brute == False  ->  BG-counterexample on an n=12
satisfies-none exemplar (headline).  Also reports near-misses (bg-cyclic
all-blocked systems = self-blocking evidence).

usage: exp24_others215_attack.py [iters] [seed] [--which 215|217]
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from itertools import product

from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.peel import PeelState
from tools.recolor import Instance


def load(which=215):
    R = load_dot(f"data/n12_none/others/others_{which}.dot")
    assert spines(R) == [(11, 11)]
    return R


# path vocabulary on others_215 colours:
#   entries: deep road [1,10,4] (side 7 at cell 1), shallow road [5]
#   exits:   0-road [0,9,3] (entrant 6), 2-road [2,8]
STARTS = [5, 1, 10, 4, 6, 2, 0, 9]
ROLE_PATHS_215 = None


def vocab(R):
    """All PR paths grouped by usefulness."""
    out = []
    for a in range(R.k):
        for b in range(R.k):
            if a != b and R.leq(a, b):
                out.append((a, b))
    return out


def check(inst, stats, hits, tag, max_free=8):
    oi = OrientInstance(inst)
    if not oi.pr_ok:
        return
    nfree = 0
    for k, c in enumerate(oi.conflicts):
        a, b = oi.usable(c)
        if not a and not b:
            stats["dead"] += 1
            return
        nfree += (a and b)
    if nfree == 0 or nfree > max_free:
        stats["skip"] += 1
        return
    st = PeelState(inst, (11, 11))
    stats["checked"] += 1
    if not st.bg_acyclic:
        # all-blocked systems that self-block are near-misses
        stats["bg_cyclic"] += 1
        return
    bo = brute_orient(inst)
    stats["yes" if bo else "NO_bg_ok"] += 1
    if not bo:
        hits.append((tag, inst))
        print(f"*** HIT ({tag}): invariants OK, brute=No, n={inst.n} ***")
        print(f"    alpha={list(inst.alpha)}")
        print(f"    beta ={list(inst.beta)}")
        print(f"    edges={inst.edges}")


def seed_system(R):
    """The hand-designed 12-token mixed system (expected bg-cyclic — verify)."""
    toks = {
        "a1": (5, 9), "b1": (1, 2), "a2": (5, 9), "b2": (1, 2),
        "g1": (10, 7), "m1": (4, 3), "g2": (10, 7), "m2": (4, 3),
        "v1": (1, 0), "w1": (4, 8), "v2": (1, 0), "w2": (4, 8),
    }
    E = [("a1", "b1"), ("a2", "b2"),
         ("b1", "g1"), ("g1", "m1"), ("m1", "a1"),
         ("b2", "g2"), ("g2", "m2"), ("m2", "a2"),
         ("a1", "v1"), ("v1", "w1"), ("w1", "b2"),
         ("a2", "v2"), ("v2", "w2"), ("w2", "b1")]
    order = list(toks)
    idx = {n: i for i, n in enumerate(order)}
    return Instance(len(order), [(idx[u], idx[v]) for u, v in E],
                    [toks[n][0] for n in order],
                    [toks[n][1] for n in order], R)


def mutate(inst, rng, paths):
    """Random mutation: change one token's path / toggle one edge."""
    alpha, beta = list(inst.alpha), list(inst.beta)
    edges = set((min(u, v), max(u, v)) for u, v in inst.edges)
    op = rng.random()
    if op < 0.5:
        t = rng.randrange(inst.n)
        a, b = paths[rng.randrange(len(paths))]
        alpha[t], beta[t] = a, b
    elif op < 0.8 and len(edges) > 4:
        edges.discard(rng.choice(sorted(edges)))
    else:
        u, v = rng.randrange(inst.n), rng.randrange(inst.n)
        if u != v:
            edges.add((min(u, v), max(u, v)))
    edges = [(u, v) for u, v in edges
             if alpha[u] != alpha[v] and beta[u] != beta[v]]
    return Instance(inst.n, edges, alpha, beta, inst.R)


def role_random(R, rng, paths, n):
    """Role-biased random instance."""
    weights = []
    for (a, b) in paths:
        w = 1.0
        if a in (5, 1) and R.leq(11, b) and b != 11:
            w = 6.0          # crossers from the two entry roads
        elif a in (10, 4, 6):
            w = 4.0          # relay shapes
        elif a in (2, 0):
            w = 1.5          # exit parkers
        weights.append(w)
    toks = rng.choices(paths, weights=weights, k=n)
    alpha = [t[0] for t in toks]
    beta = [t[1] for t in toks]
    from tools.orient import diagonal
    P = [R.path(a, b) for a, b in toks]
    edges = []
    order = list(range(n))
    rng.shuffle(order)
    placed = [order[0]]
    for wtok in order[1:]:
        anchors = [a for a in placed
                   if alpha[a] != alpha[wtok] and beta[a] != beta[wtok]
                   and diagonal(P[a], P[wtok]) is not None]
        if anchors:
            a = rng.choice(anchors)
            edges.append((min(a, wtok), max(a, wtok)))
        placed.append(wtok)
    for u in range(n):
        for v in range(u + 1, n):
            if (u, v) in edges or alpha[u] == alpha[v] or beta[u] == beta[v]:
                continue
            if diagonal(P[u], P[v]) is not None and rng.random() < 0.22:
                edges.append((u, v))
    return Instance(n, edges, alpha, beta, R)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    iters = int(args[0]) if args else 4000
    seed = int(args[1]) if len(args) > 1 else 1
    which = 217 if "--which" in sys.argv and "217" in sys.argv else 215
    R = load(which)
    rng = random.Random(seed)
    paths = vocab(R)
    stats = Counter()
    hits = []

    # seed + mutations
    inst0 = seed_system(R)
    st0 = PeelState(inst0, (11, 11))
    print(f"seed 12-token system: invariants={st0.invariant_report()}")
    check(inst0, stats, hits, "seed")
    pool = [inst0]
    for t in range(iters // 2):
        base = pool[rng.randrange(len(pool))]
        m = mutate(base, rng, paths)
        if m.is_proper(m.alpha) and m.is_proper(m.beta):
            check(m, stats, hits, f"mut{t}")
            if rng.random() < 0.25 and len(pool) < 60:
                pool.append(m)
        if t % 500 == 499:
            print(f"[mut {t+1}] {dict(stats)}", flush=True)

    # role-random sweeps
    for t in range(iters // 2):
        inst = role_random(R, rng, paths, rng.randrange(6, 14))
        if inst.is_proper(inst.alpha) and inst.is_proper(inst.beta):
            check(inst, stats, hits, f"rnd{t}")
        if t % 500 == 499:
            print(f"[rnd {t+1}] {dict(stats)}", flush=True)

    print(f"\n== others_{which} TOTAL ==", dict(stats))
    print(f"hits: {len(hits)}")
    if not hits:
        print("No BG-counterexample found on this exemplar.")


if __name__ == "__main__":
    main()
