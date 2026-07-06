"""exp25: escape-safety — a poly-checkable capability condition on R
(the results11 escape-orientation analysis, generalized).

For a single-spine multitree R (corridor x->y, M<=1), build the shape-event
digraph Delta(R): nodes = (path-shape, milestone position); arcs = chains +
every forced-bundle arc type over ordered shape pairs (u leads v) that could
be G-adjacent (alpha's and beta's distinct).  Define per crossing shape t:

  tgt(t): Dep(t) receives a bundle in-arc from a different shape
          (its departure can be conditionally delayed by a leader);
  src(t): from the hop-landing events of t (A(t), and T(t) for M=1),
          Delta reaches some foreign shape's Dep-event
          (t can conditionally delay someone else's departure).

A free-pair shape {p, q} is ESCAPABLE iff not all four of
src(p), tgt(p), src(q), tgt(q) hold: then one orientation of the pair cannot
participate in any conditional cycle.  R is **escape-safe** iff every
free-pair shape is escapable.

  Escape-safe  =>  (conjecture, modulo the catalogue lemma) BG-completeness
  holds on R: orient every free pair to its non-participating side; no
  D_sigma-cycle can exist; Pi(sigma*) cycles would be Pi_bg-cycles.

Capabilities are OVERCOUNTED (adjacency wiring, properness of runs, leak
containment all ignored), which only shrinks the escape-safe class — the
sound direction for the poly-side conjecture.

usage: exp25_escape_safety.py
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from tools.orient import diagonal, load_dot, spines
from tools.recolor import Recolorability


def analyze(R: Recolorability, verbose=False):
    sp = spines(R)
    if len(sp) != 1:
        return None
    x, y = sp[0]
    M = len(R.path(x, y)) - 1
    if M > 1:
        return None

    shapes: List[Tuple[int, int, List[int]]] = []
    for a in range(R.k):
        for b in range(R.k):
            if a != b and R.leq(a, b):
                shapes.append((a, b, R.path(a, b)))
    S = len(shapes)
    # node id = (shape_idx, pos 1..L)
    offs = []
    tot = 0
    for si, (a, b, P) in enumerate(shapes):
        offs.append(tot - 1)
        tot += len(P) - 1
    adj: List[List[int]] = [[] for _ in range(tot)]
    inn_dep_foreign = [False] * S

    def nid(si, pos):
        return offs[si] + pos

    # chains
    for si, (a, b, P) in enumerate(shapes):
        for p in range(1, len(P) - 1):
            adj[nid(si, p)].append(nid(si, p + 1))

    # events per shape
    A_pos: List[Optional[int]] = [None] * S
    T_pos: List[Optional[int]] = [None] * S
    Dep_pos: List[Optional[int]] = [None] * S
    for si, (a, b, P) in enumerate(shapes):
        if x in P:
            px = P.index(x)
            if px >= 1:
                A_pos[si] = px
            if x != y and px < len(P) - 1:
                T_pos[si] = px + 1
        if y in P:
            py = P.index(y)
            if py < len(P) - 1:
                Dep_pos[si] = py + 1
    crossing = [si for si in range(S) if Dep_pos[si] is not None
                and (A_pos[si] is not None or shapes[si][0] in (x, y))]

    # forced bundle arc types over ordered shape pairs
    free_pair_shapes = []
    for ui, (ua, ub, UP) in enumerate(shapes):
        for vi, (va, vb, VP) in enumerate(shapes):
            if ui == vi or ua == va or ub == vb:
                continue
            d = diagonal(UP, VP)
            if d is None:
                continue
            i, j, m = d
            Lu, Lv = len(UP) - 1, len(VP) - 1
            u_leads = (i + m < Lu) and (j >= 1)
            v_leads = (j + m < Lv) and (i >= 1)
            if u_leads and v_leads:
                if ui < vi:
                    free_pair_shapes.append((ui, vi))
                continue
            if u_leads:
                for t in range(m + 1):
                    src_n, dst_n = nid(ui, i + t + 1), nid(vi, j + t)
                    if j + t >= 1:
                        adj[src_n].append(dst_n)
                        if Dep_pos[vi] is not None and j + t == Dep_pos[vi]:
                            inn_dep_foreign[vi] = True
            # v_leads-only handled when the loop visits (vi, ui)

    # reachability: src(t) = from hop-landing events to a foreign Dep node
    dep_nodes = {nid(si, Dep_pos[si]): si
                 for si in range(S) if Dep_pos[si] is not None}

    def reaches_foreign_dep(si) -> bool:
        starts = []
        if A_pos[si] is not None:
            starts.append(nid(si, A_pos[si]))
        if T_pos[si] is not None:
            starts.append(nid(si, T_pos[si]))
        if not starts:
            return False
        seen = set(starts)
        stack = list(starts)
        while stack:
            n = stack.pop()
            if n in dep_nodes and dep_nodes[n] != si:
                return True
            for w in adj[n]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        return False

    src = {si: reaches_foreign_dep(si) for si in crossing}
    tgt = {si: inn_dep_foreign[si] for si in crossing}

    bad_pairs = []
    for (ui, vi) in free_pair_shapes:
        if (src.get(ui) and tgt.get(ui) and src.get(vi) and tgt.get(vi)):
            bad_pairs.append((ui, vi))
    if verbose and bad_pairs:
        for ui, vi in bad_pairs[:6]:
            print(f"    non-escapable pair: {shapes[ui][:2]} / {shapes[vi][:2]}")
    return {
        "M": M, "n_shapes": S, "n_free_pair_shapes": len(free_pair_shapes),
        "n_fully_capable": sum(1 for si in crossing
                               if src.get(si) and tgt.get(si)),
        "escape_safe": not bad_pairs, "n_bad_pairs": len(bad_pairs),
    }


def main():
    print("== the two hardness multitrees (expect NOT escape-safe) ==")
    from tools.gadgets import SharedBuilder
    from experiments.exp22_saddle_traps_v2 import SaddleV3
    for nm, B in (("R* (M=1, 18col)", SharedBuilder()),
                  ("R*_0 saddle (19col)", SaddleV3())):
        R = Recolorability(len(B.names), B.arcs)
        r = analyze(R)
        print(f"  {nm}: {r}")

    print("== the 247 satisfies-none exemplars ==")
    unsafe = []
    skipped = 0
    files = [(f"n11/others_{i}", f"data/n11_none/others/others_{i}.dot")
             for i in range(1, 10)]
    files += [(f"n12/others_{i}", f"data/n12_none/others/others_{i}.dot")
              for i in range(1, 239)]
    n_safe = 0
    for name, path in files:
        R = load_dot(path)
        r = analyze(R)
        if r is None:
            skipped += 1
            continue
        if r["escape_safe"]:
            n_safe += 1
        else:
            unsafe.append((name, r))
    print(f"  single-spine M<=1 analyzed: {n_safe + len(unsafe)}, "
          f"skipped (multi-spine or M>1): {skipped}")
    print(f"  escape-safe: {n_safe};  NOT escape-safe: {len(unsafe)}")
    for name, r in unsafe[:12]:
        print(f"    UNSAFE: {name}: {r}")
        analyze(load_dot(f"data/{name.split('/')[0].replace('n','n')}_none/"
                         f"others/{name.split('/')[1]}.dot"), verbose=True)


if __name__ == "__main__":
    main()
