"""Orientation reformulation (ORIENT-TO-ACYCLIC) for multitree recoloring.

Re-implemented from docs/report_research_session_1_5.md §2.5–2.6 (Session 4–6):

* Lemma 22.1  (monotone token sliding): vertex v's colour moves one step at a
  time along the unique R-path P_v = path(alpha(v), beta(v)).
* Lemma 22.2  (single diagonal): for an edge {u,v} of G the shared colours of
  P_u, P_v form one contiguous equal-offset diagonal block
  {(i+t, j+t) : 0 <= t <= m}  (asserted at runtime).
* Theorem 22.4 (Reformulation): the instance is Yes  <=>  each conflict edge
  can pick a *usable* orientation (u-leads / v-leads) such that the milestone
  precedence digraph Pi (token chains + all chosen bundles) is acyclic.

Milestones: (v, p) = event "token v reaches position p", p = 1..L_v; position-0
milestones are 'already happened' (the ZERO super-source of the report) and are
dropped: arcs out of them are trivially satisfied, and a usable bundle never
points into one.

Bundles:  u-leads  =  { (u, i+t+1) -> (v, j+t)  :  0 <= t <= m }
          ("u passes cell t+1 of the block before v arrives at cell t",
           i.e. u stays strictly ahead through the whole shared block).
Usability (formability + ZERO-freeness, Lemma 27.2):
          u-leads usable  <=>  i+m < L_u  and  j >= 1.

Free edge (both usable) <=> shared block strictly interior to both paths
<=> block starts at a merge and ends at a split of R  (Lemma 29.1).
"""
from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from tools.recolor import Instance, Recolorability

Edge = Tuple[int, int]
Conflict = Tuple[int, int, int, int, int]  # (u, v, i, j, m)


# ----------------------------------------------------------------------------
# dot loading & R-level structure
# ----------------------------------------------------------------------------

def load_dot(path: str) -> Recolorability:
    """Load a digraph .dot file (as written by FTMR's search) into a
    Recolorability."""
    arcs = []
    maxv = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip().rstrip(";")
            if "->" not in line:
                continue
            a, b = line.split("->")
            a, b = int(a), int(b)
            arcs.append((a, b))
            maxv = max(maxv, a, b)
    return Recolorability(maxv + 1, arcs)


def merges(R: Recolorability) -> List[int]:
    return [c for c in range(R.k) if len(R.inn[c]) >= 2]


def splits(R: Recolorability) -> List[int]:
    return [c for c in range(R.k) if len(R.out[c]) >= 2]


def spines(R: Recolorability) -> List[Tuple[int, int]]:
    """All merge⇝split pairs (x, y): x merge, y split, x <=_R y (x == y is a
    saddle).  By Lemma 29.1 the free-edge blocks are exactly the paths [x,y]
    over the spines of R."""
    return [(x, y) for x in merges(R) for y in splits(R) if R.leq(x, y)]


# ----------------------------------------------------------------------------
# conflicts and diagonals
# ----------------------------------------------------------------------------

def token_paths(inst: Instance) -> Optional[List[List[int]]]:
    """P_v = the unique path alpha(v) -> beta(v); None iff (PR) fails."""
    P = []
    for v in range(inst.n):
        p = inst.R.path(inst.alpha[v], inst.beta[v])
        if p is None:
            return None
        P.append(p)
    return P


def diagonal(Pu: Sequence[int], Pv: Sequence[int]
             ) -> Optional[Tuple[int, int, int]]:
    """Shared colours of Pu, Pv as (i, j, m): cells {(i+t, j+t): 0<=t<=m}.
    Returns None if disjoint.  Asserts Lemma 22.2 (single contiguous
    equal-offset diagonal — a multitree property)."""
    pos_v = {c: q for q, c in enumerate(Pv)}
    common = sorted((p, pos_v[c]) for p, c in enumerate(Pu) if c in pos_v)
    if not common:
        return None
    i, j = common[0]
    for t, (p, q) in enumerate(common):
        assert p == i + t and q == j + t, (
            f"non-diagonal conflict: {common} (not a multitree?)")
    return i, j, len(common) - 1


class OrientInstance:
    """Conflict structure of (G, alpha, beta) under R, ready for orientation
    search."""

    def __init__(self, inst: Instance):
        self.inst = inst
        self.P = token_paths(inst)
        self.pr_ok = self.P is not None
        self.conflicts: List[Conflict] = []
        if not self.pr_ok:
            return
        seen = set()
        for (u, v) in inst.edges:
            key = (min(u, v), max(u, v))
            if key in seen:
                continue
            seen.add(key)
            d = diagonal(self.P[u], self.P[v])
            if d is not None:
                self.conflicts.append((u, v) + d)

    def L(self, v: int) -> int:
        return len(self.P[v]) - 1

    def usable(self, c: Conflict) -> Tuple[bool, bool]:
        """(u-leads usable, v-leads usable)."""
        u, v, i, j, m = c
        return (i + m < self.L(u) and j >= 1,
                j + m < self.L(v) and i >= 1)

    def status(self, c: Conflict) -> str:
        a, b = self.usable(c)
        if a and b:
            return "free"
        if not a and not b:
            return "dead"          # shadow-overtake: single-edge No-certificate
        return "forced"

    def bundle(self, c: Conflict, leader: str) -> List[Tuple[Tuple[int, int],
                                                             Tuple[int, int]]]:
        """Precedence arcs of the chosen orientation; leader in {'u','v'}."""
        u, v, i, j, m = c
        if leader == "u":
            return [((u, i + t + 1), (v, j + t)) for t in range(m + 1)]
        return [((v, j + t + 1), (u, i + t)) for t in range(m + 1)]

    # ---- Pi construction and acyclicity ------------------------------------
    def _milestone_ids(self):
        offset = []
        tot = 0
        for v in range(self.inst.n):
            offset.append(tot - 1)          # id of (v,p) = offset[v] + p
            tot += self.L(v)                # milestones p = 1..L_v
        return offset, tot

    def _pi_graph(self, choice: Dict[int, str]):
        """Adjacency of Pi = chains + bundles of the conflicts in `choice`
        (a partial choice is allowed: unlisted conflicts contribute nothing)."""
        offset, tot = self._milestone_ids()
        adj: List[List[int]] = [[] for _ in range(tot)]
        indeg = [0] * tot

        def add(a, b):
            (va, pa), (vb, pb) = a, b
            if pa == 0:
                return              # source already happened: no constraint
            assert pb >= 1, f"arc into position-0 milestone {b} (unusable bundle chosen)"
            x, y = offset[va] + pa, offset[vb] + pb
            adj[x].append(y)
            indeg[y] += 1

        for v in range(self.inst.n):
            for p in range(1, self.L(v)):
                add((v, p), (v, p + 1))
        for k, o in choice.items():
            for a, b in self.bundle(self.conflicts[k], o):
                add(a, b)
        return offset, tot, adj, indeg

    def pi_acyclic_partial(self, choice: Dict[int, str]) -> bool:
        """Acyclicity of chains + the bundles present in `choice` (partial OK)."""
        offset, tot, adj, indeg = self._pi_graph(choice)
        stack = [x for x in range(tot) if indeg[x] == 0]
        seen = 0
        while stack:
            x = stack.pop()
            seen += 1
            for y in adj[x]:
                indeg[y] -= 1
                if indeg[y] == 0:
                    stack.append(y)
        return seen == tot

    def topo_positions(self, choice: Dict[int, str]) -> Dict[Tuple[int, int], int]:
        """Topological positions of milestones in chains+chosen bundles
        (must be acyclic).  Deterministic: min-id-first Kahn.  Position-0
        milestones get position -1."""
        import heapq
        offset, tot, adj, indeg = self._pi_graph(choice)
        heap = [x for x in range(tot) if indeg[x] == 0]
        heapq.heapify(heap)
        pos_arr = [-2] * tot
        t = 0
        while heap:
            x = heapq.heappop(heap)
            pos_arr[x] = t
            t += 1
            for y in adj[x]:
                indeg[y] -= 1
                if indeg[y] == 0:
                    heapq.heappush(heap, y)
        assert t == tot, "topo_positions called on cyclic Pi"
        out: Dict[Tuple[int, int], int] = {}
        for v in range(self.inst.n):
            out[(v, 0)] = -1
            for p in range(1, self.L(v) + 1):
                out[(v, p)] = pos_arr[offset[v] + p]
        return out

    def pi_acyclic(self, choice: Dict[int, str]) -> bool:
        """choice: conflict index -> 'u'/'v' for every conflict."""
        return self.pi_acyclic_partial(choice)


def brute_orient(inst: Instance, max_free: int = 22) -> bool:
    """Reformulation Theorem 22.4 as a decision procedure: exhaustively try
    all usable orientations of free conflict edges (forced ones fixed)."""
    oi = OrientInstance(inst)
    if not oi.pr_ok:
        return False
    choice: Dict[int, str] = {}
    free: List[int] = []
    for k, c in enumerate(oi.conflicts):
        a, b = oi.usable(c)
        if not a and not b:
            return False
        if a and b:
            free.append(k)
        else:
            choice[k] = "u" if a else "v"
    if len(free) > max_free:
        raise RuntimeError(f"too many free edges: {len(free)}")
    for combo in product("uv", repeat=len(free)):
        choice.update(zip(free, combo))
        if oi.pi_acyclic(choice):
            return True
    return False
