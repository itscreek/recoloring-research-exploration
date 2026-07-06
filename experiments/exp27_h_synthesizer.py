"""exp27: automatic H-synthesis from escape-safety witnesses.

Sharpened criterion (vs exp25): a free-pair shape {p, q} is an H-candidate
iff  A(q) ~Delta~> Dep(p)  AND  A(p) ~Delta~> Dep(q)  (direct partner
reachability in the shape-event digraph).  For each such pair, extract the
two shortest Delta-paths, instantiate one token per maximal same-shape run
(the endpoint runs ARE the pair tokens), wire G along the bundle arcs +
the pair edge, and machine-verify:

    proper + PR + no-dead + Pi_bg acyclic + both orientations blocked
    + brute_orient == False   (+ exact_reachable when n <= 10)

Run over all single-spine M<=1 satisfies-none exemplars: expected to
reproduce the others_215 H (exp26) and settle which of the exp25-unsafe
exemplars genuinely carry H's.

usage: exp27_h_synthesizer.py [--exact]
"""
from __future__ import annotations

import sys
from collections import deque
from typing import Dict, List, Optional, Tuple

from tools.orient import OrientInstance, brute_orient, diagonal, load_dot, spines
from tools.peel import PeelState
from tools.recolor import Instance, Recolorability, exact_reachable


class Delta:
    def __init__(self, R: Recolorability):
        self.R = R
        sp = spines(R)
        assert len(sp) == 1
        self.x, self.y = sp[0]
        self.M = len(R.path(self.x, self.y)) - 1
        assert self.M <= 1
        self.shapes: List[Tuple[int, int, List[int]]] = [
            (a, b, R.path(a, b)) for a in range(R.k) for b in range(R.k)
            if a != b and R.leq(a, b)]
        self.sid = {(a, b): i for i, (a, b, _) in enumerate(self.shapes)}
        self.offs, tot = [], 0
        for (a, b, P) in self.shapes:
            self.offs.append(tot - 1)
            tot += len(P) - 1
        self.tot = tot
        self.adj: List[List[int]] = [[] for _ in range(tot)]
        # (node -> node) arc annotated with (leader_shape, follower_shape)
        self.arc_pair: Dict[Tuple[int, int], Tuple[int, int]] = {}
        for si, (a, b, P) in enumerate(self.shapes):
            for p in range(1, len(P) - 1):
                self.adj[self.nid(si, p)].append(self.nid(si, p + 1))
        self.A_pos: List[Optional[int]] = [None] * len(self.shapes)
        self.Dep_pos: List[Optional[int]] = [None] * len(self.shapes)
        for si, (a, b, P) in enumerate(self.shapes):
            if self.x in P and P.index(self.x) >= 1:
                self.A_pos[si] = P.index(self.x)
            if self.y in P and P.index(self.y) < len(P) - 1:
                self.Dep_pos[si] = P.index(self.y) + 1
        self.free_shape_pairs = []
        for ui, (ua, ub, UP) in enumerate(self.shapes):
            for vi, (va, vb, VP) in enumerate(self.shapes):
                if ui == vi or ua == va or ub == vb:
                    continue
                d = diagonal(UP, VP)
                if d is None:
                    continue
                i, j, m = d
                ul = (i + m < len(UP) - 1) and (j >= 1)
                vl = (j + m < len(VP) - 1) and (i >= 1)
                if ul and vl:
                    if ui < vi:
                        self.free_shape_pairs.append((ui, vi))
                    continue
                if ul:
                    for t in range(m + 1):
                        if j + t >= 1:
                            s, d2 = self.nid(ui, i + t + 1), self.nid(vi, j + t)
                            self.adj[s].append(d2)
                            self.arc_pair[(s, d2)] = (ui, vi)

    def nid(self, si, p):
        return self.offs[si] + p

    def node_shape(self, n):
        lo, hi = 0, len(self.shapes) - 1
        # linear ok (small)
        for si, (a, b, P) in enumerate(self.shapes):
            if self.offs[si] + 1 <= n <= self.offs[si] + len(P) - 1:
                return si, n - self.offs[si]
        raise ValueError(n)

    def path_between(self, si_from, si_to, rng=None) -> Optional[List[int]]:
        """A Delta path from A(si_from) to Dep(si_to); randomized arc order
        when rng is given (to sample alternative witnesses)."""
        if self.A_pos[si_from] is None or self.Dep_pos[si_to] is None:
            return None
        s = self.nid(si_from, self.A_pos[si_from])
        t = self.nid(si_to, self.Dep_pos[si_to])
        par = {s: None}
        q = deque([s])
        while q:
            n = q.popleft()
            if n == t:
                out = []
                while n is not None:
                    out.append(n)
                    n = par[n]
                return out[::-1]
            nbrs = list(self.adj[n])
            if rng is not None:
                rng.shuffle(nbrs)
            for w in nbrs:
                if w not in par:
                    par[w] = n
                    q.append(w)
        return None

    def sample_paths(self, si_from, si_to, rng, tries=14) -> List[List[int]]:
        """Distinct witness paths, preferring bundle-first exits and
        leak-free (c-avoiding) deliveries via randomized DFS."""
        out = []
        seen = set()
        p0 = self.path_between(si_from, si_to)
        if p0 is None:
            return []
        for _ in range(tries):
            # randomized DFS
            s = self.nid(si_from, self.A_pos[si_from])
            t = self.nid(si_to, self.Dep_pos[si_to])
            par = {s: None}
            stack = [s]
            found = False
            while stack:
                n = stack.pop()
                if n == t:
                    found = True
                    break
                nbrs = list(self.adj[n])
                rng.shuffle(nbrs)
                for w in nbrs:
                    if w not in par:
                        par[w] = n
                        stack.append(w)
            if not found:
                continue
            path = []
            n = t
            while n is not None:
                path.append(n)
                n = par[n]
            path = path[::-1]
            key = tuple(path)
            if key not in seen:
                seen.add(key)
                out.append(path)
        if tuple(p0) not in seen:
            out.append(p0)
        return out


def synthesize(D: Delta, ui, vi, p1=None, p2=None):
    """Build the H instance from two witness paths; None if unbuildable."""
    if p1 is None:
        p1 = D.path_between(vi, ui)     # A(v) ~> Dep(u): blocks u-leads
    if p2 is None:
        p2 = D.path_between(ui, vi)     # A(u) ~> Dep(v): blocks v-leads
    if p1 is None or p2 is None:
        return None
    toks: List[Tuple[int, int]] = []
    edges = set()

    def instantiate(path, tok_first, tok_last):
        """One token per maximal same-shape run; ends mapped to pair tokens."""
        runs = []
        for n in path:
            si, pos = D.node_shape(n)
            if runs and runs[-1][0] == si:
                continue
            runs.append((si, n))
        ids = []
        for r, (si, n0) in enumerate(runs):
            if r == 0:
                ids.append(tok_first)
            elif r == len(runs) - 1:
                ids.append(tok_last)
            else:
                a, b, _ = D.shapes[si]
                toks.append((a, b))
                ids.append(len(toks) - 1)
        # sanity: run endpoints have the right shapes
        for r in range(len(runs) - 1):
            edges.add((min(ids[r], ids[r + 1]), max(ids[r], ids[r + 1])))
        return runs

    ua, ub, _ = D.shapes[ui]
    va, vb, _ = D.shapes[vi]
    toks.append((ua, ub))
    U = 0
    toks.append((va, vb))
    V = 1
    r1 = instantiate(p1, V, U)
    r2 = instantiate(p2, U, V)
    if D.node_shape(p1[0])[0] != vi or D.node_shape(p1[-1])[0] != ui:
        return None
    if D.node_shape(p2[0])[0] != ui or D.node_shape(p2[-1])[0] != vi:
        return None
    edges.add((min(U, V), max(U, V)))
    alpha = [t[0] for t in toks]
    beta = [t[1] for t in toks]
    for (i, j) in edges:
        if alpha[i] == alpha[j] or beta[i] == beta[j]:
            return None
    return Instance(len(toks), sorted(edges), alpha, beta, D.R), U, V


def try_R(name, R, do_exact=False, combo_budget=60, seed=11):
    import random
    try:
        D = Delta(R)
    except AssertionError:
        return None
    rng = random.Random(seed)
    n_cand = 0
    for (ui, vi) in D.free_shape_pairs:
        P1s = D.sample_paths(vi, ui, rng)
        P2s = D.sample_paths(ui, vi, rng)
        if not P1s or not P2s:
            continue
        combos = [(p1, p2) for p1 in P1s for p2 in P2s]
        rng.shuffle(combos)
        for p1, p2 in combos[:combo_budget]:
            got = synthesize(D, ui, vi, p1, p2)
            if got is None:
                continue
            n_cand += 1
            inst, U, V = got
            st = PeelState(inst, (D.x, D.y))
            if not st.invariants_ok or len(st.free) != 1 or st.dead:
                continue
            bo = brute_orient(inst)
            if bo is False:
                ex = None
                if do_exact and inst.n <= 10:
                    ex = exact_reachable(inst)
                    assert ex is False
                print(f"  {name}: H VERIFIED n={inst.n} pair "
                      f"{D.shapes[ui][:2]}/{D.shapes[vi][:2]}"
                      f"{'  exact=No' if ex is False else ''}")
                return ("H", inst)
    print(f"  {name}: no verified H ({n_cand} candidates tried)")
    return None


def main():
    do_exact = "--exact" in sys.argv
    files = [(f"n11/others_{i}", f"data/n11_none/others/others_{i}.dot")
             for i in range(1, 10)]
    files += [(f"n12/others_{i}", f"data/n12_none/others/others_{i}.dot")
              for i in range(1, 239)]
    n_h = 0
    n_ana = 0
    hs = []
    for name, path in files:
        R = load_dot(path)
        sp = spines(R)
        if len(sp) != 1 or len(R.path(*sp[0])) - 1 > 1:
            continue
        n_ana += 1
        r = try_R(name, R, do_exact)
        if r:
            n_h += 1
            hs.append(name)
    print(f"\n== {n_ana} single-spine M<=1 exemplars: verified H on {n_h} ==")
    print("H-carriers:", hs)


if __name__ == "__main__":
    main()
