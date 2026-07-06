"""Core utilities for the recoloring problem under R-recolorability constraints.

R is a multitree (DAG with at most one directed path between any two vertices)
on color set {0,...,k-1}.  An arc (c,d) in R means color c may be directly
recolored to d (one step).  Colorings considered are PROPER colorings of G.

A move: pick a vertex v, change its colour from c to d where (c,d) in A(R),
and the resulting colouring is still proper.
"""
from __future__ import annotations

from collections import deque
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

Edge = Tuple[int, int]


class Recolorability:
    """A multitree recolorability digraph R on colors 0..k-1."""

    def __init__(self, num_colors: int, arcs: Sequence[Edge]):
        self.k = num_colors
        self.arcs = [(int(a), int(b)) for a, b in arcs]
        self.out: List[List[int]] = [[] for _ in range(self.k)]
        self.inn: List[List[int]] = [[] for _ in range(self.k)]
        self.arc_set = set(self.arcs)
        for a, b in self.arcs:
            self.out[a].append(b)
            self.inn[b].append(a)
        self._reach: Optional[List[List[bool]]] = None
        self._path: Dict[Tuple[int, int], Optional[List[int]]] = {}
        self._compute_reach()

    def _compute_reach(self) -> None:
        k = self.k
        reach = [[False] * k for _ in range(k)]
        for s in range(k):
            reach[s][s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                for w in self.out[u]:
                    if not reach[s][w]:
                        reach[s][w] = True
                        stack.append(w)
        self._reach = reach

    def reachable(self, c: int, d: int) -> bool:
        return self._reach[c][d]

    def leq(self, c: int, d: int) -> bool:
        return self._reach[c][d]

    def path(self, c: int, d: int) -> Optional[List[int]]:
        """Unique directed path c -> d (list of vertices) or None."""
        if (c, d) in self._path:
            return self._path[(c, d)]
        if not self.reachable(c, d):
            self._path[(c, d)] = None
            return None
        # BFS for the (unique) path
        parent = {c: -1}
        q = deque([c])
        while q:
            u = q.popleft()
            if u == d:
                break
            for w in self.out[u]:
                if w not in parent and self.reachable(w, d):
                    parent[w] = u
                    q.append(w)
        seq = [d]
        while seq[-1] != c:
            seq.append(parent[seq[-1]])
        seq.reverse()
        self._path[(c, d)] = seq
        return seq

    def interval(self, c: int, d: int) -> Optional[set]:
        p = self.path(c, d)
        return set(p) if p is not None else None

    def in_interval(self, x: int, c: int, d: int) -> bool:
        """x in [c,d]?"""
        return self.reachable(c, x) and self.reachable(x, d)

    def next_color(self, c: int, d: int) -> int:
        """The colour after c on the path c->d (c != d)."""
        p = self.path(c, d)
        return p[1]


# ----------------------------------------------------------------------------
# Instances (G, alpha, beta)
# ----------------------------------------------------------------------------

class PathRelationGraph:
    """Path relation graph P_R for a multitree R."""

    def __init__(self, R: Recolorability):
        self.R = R
        self.verts: List[Tuple[int, int]] = []  # [c,d] pairs
        for c in range(R.k):
            for d in range(R.k):
                if R.reachable(c, d):
                    self.verts.append((c, d))
        self.vid = {p: i for i, p in enumerate(self.verts)}
        n = len(self.verts)
        self.out: List[set] = [set() for _ in range(n)]
        for i, (a, b) in enumerate(self.verts):
            for j, (c, d) in enumerate(self.verts):
                if i == j:
                    continue
                # arc (i,j) iff c in [a,b] or b in [c,d]
                if R.in_interval(c, a, b) or R.in_interval(b, c, d):
                    self.out[i].add(j)
        self.arc = set()
        for i in range(n):
            for j in self.out[i]:
                self.arc.add((i, j))

    def s(self, i: int) -> int:
        return self.verts[i][0]

    def t(self, i: int) -> int:
        return self.verts[i][1]

    def plus(self, i: int) -> int:
        a, b = self.verts[i]
        if a == b:
            return i
        nc = self.R.next_color(a, b)
        return self.vid[(nc, b)]

    def is_adjacent(self, i: int, j: int) -> bool:
        return (i, j) in self.arc

    def remove_2cycles_out(self) -> List[set]:
        """Adjacency with arcs belonging to a length-2 cycle removed."""
        out2 = [set() for _ in range(len(self.verts))]
        for i in range(len(self.verts)):
            for j in self.out[i]:
                if i in self.out[j]:
                    continue  # part of a 2-cycle -> remove
                out2[i].add(j)
        return out2


class Instance:
    def __init__(self, n: int, edges: Sequence[Edge], alpha: Sequence[int],
                 beta: Sequence[int], R: Recolorability):
        self.n = n
        self.edges = [(int(u), int(v)) for u, v in edges]
        self.adj: List[List[int]] = [[] for _ in range(n)]
        for u, v in self.edges:
            self.adj[u].append(v)
            self.adj[v].append(u)
        self.alpha = tuple(alpha)
        self.beta = tuple(beta)
        self.R = R

    def is_proper(self, col: Sequence[int]) -> bool:
        for u, v in self.edges:
            if col[u] == col[v]:
                return False
        return True

    def satisfies_PR(self) -> bool:
        return all(self.R.leq(self.alpha[v], self.beta[v]) for v in range(self.n))


# ----------------------------------------------------------------------------
# Exact solver (BFS over proper colorings)
# ----------------------------------------------------------------------------

def exact_reachable(inst: Instance) -> bool:
    """True iff there is an (alpha,beta)-reconfiguration sequence.

    Colours move only forward along R (a DAG), so the reachable set is finite.
    """
    R = inst.R
    if not inst.is_proper(inst.alpha) or not inst.is_proper(inst.beta):
        raise ValueError("alpha/beta must be proper colorings")
    if not inst.satisfies_PR():
        return False
    start = inst.alpha
    target = inst.beta
    if start == target:
        return True
    seen = {start}
    q = deque([start])
    while q:
        col = q.popleft()
        if col == target:
            return True
        for v in range(inst.n):
            c = col[v]
            for d in R.out[c]:
                # must keep moving toward beta(v): require c<=d<=beta(v)?  No:
                # any forward R-move is allowed as long as proper. But to ever
                # reach beta(v) we need d <= beta(v).  Pruning by reachability:
                if not R.leq(d, target[v]):
                    continue
                # properness
                ok = True
                for w in inst.adj[v]:
                    if col[w] == d:
                        ok = False
                        break
                if not ok:
                    continue
                nxt = col[:v] + (d,) + col[v + 1:]
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
    return False


# ----------------------------------------------------------------------------
# Auxiliary graph G_{alpha,beta} and greedy algorithm
# ----------------------------------------------------------------------------

def build_Gab(inst: Instance, alpha: Sequence[int]) -> List[set]:
    """Return adjacency (out-arcs) of directed graph G_{alpha,beta}.

    arc (v,w) iff {v,w} in E and
      ( alpha(w) in [alpha(v),beta(v)] )   [G^1]
      or ( beta(v) in [alpha(w),beta(w)] ) [G^2]
    """
    R = inst.R
    beta = inst.beta
    out = [set() for _ in range(inst.n)]
    for u, v in inst.edges:
        for (a, b) in ((u, v), (v, u)):
            # arc (a,b)?
            cond1 = R.in_interval(alpha[b], alpha[a], beta[a])
            cond2 = R.in_interval(beta[a], alpha[b], beta[b])
            if cond1 or cond2:
                out[a].add(b)
    return out


def has_2cycle(out: List[set]) -> bool:
    for v in range(len(out)):
        for w in out[v]:
            if v in out[w]:
                return True
    return False


def is_dag(out: List[set]) -> bool:
    n = len(out)
    color = [0] * n  # 0=white,1=gray,2=black

    def dfs(u: int) -> bool:
        color[u] = 1
        for w in out[u]:
            if color[w] == 1:
                return False
            if color[w] == 0 and not dfs(w):
                return False
        color[u] = 2
        return True

    for v in range(n):
        if color[v] == 0:
            if not dfs(v):
                return False
    return True


def sccs(out: List[set]) -> List[List[int]]:
    """Tarjan SCC, returns list of components."""
    n = len(out)
    index = [0]
    idx = [None] * n
    low = [0] * n
    onstack = [False] * n
    stack: List[int] = []
    comps: List[List[int]] = []

    import sys
    sys.setrecursionlimit(10000)

    def strongconnect(v: int):
        idx[v] = low[v] = index[0]
        index[0] += 1
        stack.append(v)
        onstack[v] = True
        for w in out[v]:
            if idx[w] is None:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif onstack[w]:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = stack.pop()
                onstack[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(comp)

    for v in range(n):
        if idx[v] is None:
            strongconnect(v)
    return comps


def sink_sccs(out: List[set]) -> List[List[int]]:
    """Return the sink (most downstream) SCCs."""
    comps = sccs(out)
    comp_id = {}
    for i, comp in enumerate(comps):
        for v in comp:
            comp_id[v] = i
    is_sink = [True] * len(comps)
    for v in range(len(out)):
        for w in out[v]:
            if comp_id[v] != comp_id[w]:
                is_sink[comp_id[v]] = False
    return [comps[i] for i in range(len(comps)) if is_sink[i]]


def greedy(inst: Instance, tie_break: str = "first") -> Tuple[str, Optional[list]]:
    """Run Algorithm 1.  Returns ("Yes"/"No", trace_of_colorings).

    tie_break: how to pick v among admissible vertices in a sink SCC.
      "first" : lowest index.
    """
    R = inst.R
    if not inst.satisfies_PR():
        return "No", None
    alpha = tuple(inst.alpha)
    beta = inst.beta
    trace = [alpha]
    guard = 0
    maxsteps = sum(len(R.path(alpha[v], beta[v])) - 1 if R.path(alpha[v], beta[v]) else 0
                   for v in range(inst.n)) + 5
    while True:
        guard += 1
        if guard > maxsteps + 10:
            return "ERROR", trace
        out = build_Gab(inst, alpha)
        if has_2cycle(out):
            return "No", trace
        if is_dag(out):
            return "Yes", trace
        # Step 4-5: pick a sink SCC
        chosen = None
        for comp in sink_sccs(out):
            for v in sorted(comp):
                if alpha[v] == beta[v]:
                    continue
                d = R.next_color(alpha[v], beta[v])
                # properness check
                if any(alpha[w] == d for w in inst.adj[v]):
                    continue
                alpha_v = alpha[:v] + (d,) + alpha[v + 1:]
                out2 = build_Gab(inst, alpha_v)
                if not has_2cycle(out2):
                    chosen = (v, alpha_v)
                    break
            if chosen:
                break
        if chosen is None:
            return "No", trace
        alpha = chosen[1]
        trace.append(alpha)
