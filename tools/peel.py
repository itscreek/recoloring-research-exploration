"""Corridor events, webs, safety and peeling for single-short-spine multitrees.

Machinery of results03 (session 2026-07-02), extracted from exp11 into a
reusable, assertion-rich module.  Throughout, the unique spine is (x, y) with
corridor length M <= 1 (saddle when x == y).

  events   A(v) / T(v) / Dep(v) = milestone ids of v's arrival at x, arrival
           at y, departure from y (saddle: A and Dep only; T undefined).
  visitor  token whose remaining path passes y with at least one more cell
           (Dep defined).
  Pi_bg    chains + forced bundles (free pairs contribute nothing).
  web      W(v) = Pi_bg-ancestors of Dep(v), including Dep(v) itself.
  core     W°(v) = W(v) \\ {Dep(v)}  (used for web-minimality comparisons).
  Dep-minimal   no other visitor's Dep lies in W(v).
  safe     W(v) strands no free pair at one corridor cell: for each free pair
           {u,u'} and each (kin,kout) in (A,T),(T,Dep) [saddle: (A,Dep)], not
           both tokens have kin in W and kout outside W.
  peel(v)  fire W(v) in Pi_bg-topological order; properness is simulated and
           an ImproperPrefix raised on violation (= a P2-violation witness,
           which would falsify a *proved* lemma -> must be investigated).
"""
from __future__ import annotations

from typing import Dict, FrozenSet, List, Optional, Tuple

from tools.orient import OrientInstance
from tools.recolor import Instance

Conflict = Tuple[int, int, int, int, int]


class PeelError(Exception):
    """Infrastructure failure (bug in caller or module)."""


class ImproperPrefix(PeelError):
    """Firing a web produced an improper coloring: P2-violation witness."""


class PeelState:
    """Full corridor/web/safety analysis of one configuration (inst.alpha is
    the *current* coloring gamma; inst.beta the target)."""

    def __init__(self, inst: Instance, spine: Tuple[int, int]):
        self.inst = inst
        self.x, self.y = spine
        self.saddle = self.x == self.y
        self.oi = OrientInstance(inst)
        self.pr_ok = self.oi.pr_ok
        self.dead: List[int] = []
        self.forced: Dict[int, str] = {}
        self.free: List[int] = []           # conflict indices
        self._webs: Dict[int, FrozenSet[int]] = {}
        if not self.pr_ok:
            return
        for k, c in enumerate(self.oi.conflicts):
            a, b = self.oi.usable(c)
            if not a and not b:
                self.dead.append(k)
            elif a and b:
                self.free.append(k)
            else:
                self.forced[k] = "u" if a else "v"

        # --- Pi_bg over milestones -------------------------------------
        self.offset, self.tot, self.adj, indeg = self.oi._pi_graph(self.forced)
        self.mile: List[Optional[Tuple[int, int]]] = [None] * self.tot
        for v in range(inst.n):
            for p in range(1, self.oi.L(v) + 1):
                self.mile[self.offset[v] + p] = (v, p)
        # Kahn: acyclicity + one topological order
        ind = list(indeg)
        stack = [e for e in range(self.tot) if ind[e] == 0]
        order: List[int] = []
        while stack:
            e = stack.pop()
            order.append(e)
            for f in self.adj[e]:
                ind[f] -= 1
                if ind[f] == 0:
                    stack.append(f)
        self.bg_acyclic = len(order) == self.tot
        self.topo_pos = {e: t for t, e in enumerate(order)}
        self._radj: Optional[List[List[int]]] = None

        # --- corridor events -------------------------------------------
        # ev[v]: dict with milestone ids; evpos[v]: path positions
        self.ev: Dict[int, Dict[str, int]] = {}
        self.evpos: Dict[int, Dict[str, int]] = {}
        for v in range(inst.n):
            P = self.oi.P[v]
            d: Dict[str, int] = {}
            dp: Dict[str, int] = {}
            if self.saddle:
                if self.x in P:
                    pc = P.index(self.x)
                    if pc >= 1:
                        d["A"], dp["A"] = self.offset[v] + pc, pc
                    if pc < len(P) - 1:
                        d["Dep"], dp["Dep"] = self.offset[v] + pc + 1, pc + 1
            else:
                if self.x in P:
                    px = P.index(self.x)
                    if px >= 1:
                        d["A"], dp["A"] = self.offset[v] + px, px
                    if px < len(P) - 1:
                        # outdeg(x)=1 for M=1, so the next cell must be y
                        assert P[px + 1] == self.y, (P, self.x, self.y)
                        d["T"], dp["T"] = self.offset[v] + px + 1, px + 1
                if self.y in P:
                    py = P.index(self.y)
                    if self.x in P:
                        assert py == P.index(self.x) + 1
                    else:
                        # indeg(y)=1 (=x), so a path with y but not x starts at y
                        assert py == 0, (P, self.x, self.y)
                    if py >= 1:
                        assert d.get("T") == self.offset[v] + py
                    if py < len(P) - 1:
                        d["Dep"], dp["Dep"] = self.offset[v] + py + 1, py + 1
            if d:
                self.ev[v] = d
                self.evpos[v] = dp
        self.deps: Dict[int, int] = {
            v: d["Dep"] for v, d in self.ev.items() if "Dep" in d}

        # sanity: every free-pair member is a full crosser with all events
        for k in self.free:
            u, v, i, j, m = self.oi.conflicts[k]
            for t in (u, v):
                need = ("A", "Dep") if self.saddle else ("A", "T", "Dep")
                assert all(kk in self.ev.get(t, {}) for kk in need), (
                    "free-pair member missing corridor events", t,
                    self.oi.P[t], self.x, self.y)

    # --- invariants ------------------------------------------------------
    @property
    def invariants_ok(self) -> bool:
        return self.pr_ok and not self.dead and self.bg_acyclic

    def invariant_report(self) -> str:
        if not self.pr_ok:
            return "PR-fail"
        if self.dead:
            return f"dead:{self.dead}"
        if not self.bg_acyclic:
            return "bg-cyclic"
        return "ok"

    # --- webs --------------------------------------------------------------
    def _rev(self) -> List[List[int]]:
        if self._radj is None:
            self._radj = [[] for _ in range(self.tot)]
            for a in range(self.tot):
                for b in self.adj[a]:
                    self._radj[b].append(a)
        return self._radj

    def web(self, v: int) -> FrozenSet[int]:
        """Pi_bg-ancestors of Dep(v), incl. itself."""
        if v not in self._webs:
            radj = self._rev()
            S = {self.deps[v]}
            st = [self.deps[v]]
            while st:
                q = st.pop()
                for f in radj[q]:
                    if f not in S:
                        S.add(f)
                        st.append(f)
            self._webs[v] = frozenset(S)
        return self._webs[v]

    def core(self, v: int) -> FrozenSet[int]:
        return self.web(v) - {self.deps[v]}

    def dep_minimal(self) -> List[int]:
        out = []
        for v in self.deps:
            W = self.web(v)
            if not any(self.deps[z] in W for z in self.deps if z != v):
                out.append(v)
        return out

    def web_minimal(self) -> List[int]:
        """Visitors whose core is subset-minimal among all visitors' cores.
        (core-minimal => Dep-minimal, proved in-session.)"""
        vs = list(self.deps)
        out = []
        for v in vs:
            cv = self.core(v)
            if not any(self.core(z) < cv for z in vs if z != v):
                out.append(v)
        return out

    # --- safety --------------------------------------------------------------
    def stranded_pairs(self, S: FrozenSet[int]
                       ) -> List[Tuple[int, int, str]]:
        """Free pairs stranded by the (ancestor-closed) event set S:
        [(u, v, cell)] with cell in {'x','y'} ('c' for saddle)."""
        cells = ((("A", "Dep", "c"),) if self.saddle
                 else (("A", "T", "x"), ("T", "Dep", "y")))
        bad = []
        for k in self.free:
            u, v, *_ = self.oi.conflicts[k]
            for kin, kout, cell in cells:
                su = self.ev[u][kin] in S and self.ev[u][kout] not in S
                sv = self.ev[v][kin] in S and self.ev[v][kout] not in S
                if su and sv:
                    bad.append((u, v, cell))
        return bad

    def is_safe(self, v: int) -> bool:
        return not self.stranded_pairs(self.web(v))

    def safe_picks(self) -> List[int]:
        return [v for v in self.dep_minimal() if self.is_safe(v)]

    # --- peeling --------------------------------------------------------------
    def peel(self, v: int) -> Instance:
        """Fire W(v) topologically; return the residual instance.
        Raises ImproperPrefix on a properness violation (P2 witness)."""
        S = self.web(v)
        order = sorted(S, key=lambda e: self.topo_pos[e])
        state = list(self.inst.alpha)
        for e in order:
            tv, p = self.mile[e]
            assert p >= 1
            col = self.oi.P[tv][p]
            for w in self.inst.adj[tv]:
                if state[w] == col:
                    raise ImproperPrefix(
                        f"firing ({tv},{p})->colour {col} collides with "
                        f"token {w} (P2 violation witness)")
            state[tv] = col
        # chains are in Pi_bg, so fired milestones per token form a prefix
        for t in range(self.inst.n):
            fired = [self.mile[e][1] for e in S if self.mile[e][0] == t]
            if fired:
                assert sorted(fired) == list(range(1, max(fired) + 1)), (
                    "web fired a non-prefix of a chain", t, sorted(fired))
                assert state[t] == self.oi.P[t][max(fired)]
        return Instance(self.inst.n, self.inst.edges, state,
                        self.inst.beta, self.inst.R)

    def residual_after(self, v: int) -> "PeelState":
        return PeelState(self.peel(v), (self.x, self.y))


# ----------------------------------------------------------------------------
# Full solvers built on PeelState
# ----------------------------------------------------------------------------

def peel_solve(inst: Instance, spine: Tuple[int, int], rng=None,
               pick: str = "random", max_steps: int = 4000) -> bool:
    """Deterministic/randomized safe-pick peeling (the L1/L2 algorithm).
    pick: 'random' | 'first' | 'webmin' (web-minimal safe pick)."""
    cur = inst
    for _ in range(max_steps):
        st = PeelState(cur, spine)
        if not st.invariants_ok:
            return False
        if not st.free:
            return True
        safe = st.safe_picks()
        if not safe:
            return False                    # justified by L1 (P3 on Yes)
        if pick == "webmin":
            wm = [v for v in st.web_minimal() if v in safe]
            w = wm[0] if wm else safe[0]
        elif pick == "random" and rng is not None:
            w = rng.choice(safe)
        else:
            w = safe[0]
        cur = st.peel(w)
    raise PeelError("max_steps exceeded")


def peel_tree_verdicts(inst: Instance, spine: Tuple[int, int],
                       branch_cap: int = 300) -> Tuple[set, int, bool]:
    """Explore the entire branch tree over all safe Dep-minimal picks.
    Returns (verdicts, n_branches, capped)."""
    verdicts = set()
    n_branch = 0
    capped = False
    seen = {}

    def rec(cur: Instance) -> None:
        nonlocal n_branch, capped
        if capped:
            return
        key = tuple(cur.alpha)
        if key in seen:
            verdicts.add(seen[key])
            return
        st = PeelState(cur, spine)
        if not st.invariants_ok:
            verdicts.add(False)
            seen[key] = False
            return
        if not st.free:
            verdicts.add(True)
            seen[key] = True
            return
        safe = st.safe_picks()
        if not safe:
            verdicts.add(False)
            return
        for w in safe:
            n_branch += 1
            if n_branch > branch_cap:
                capped = True
                return
            rec(st.peel(w))

    rec(inst)
    return verdicts, n_branch, capped
