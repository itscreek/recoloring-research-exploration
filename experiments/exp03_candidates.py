"""exp03: candidate poly-time deciders for orientation completion + test harness.

Pipeline (general R, any instance):
  0. PR / dead-edge checks.
  1. FORCING CLOSURE: background Pi_bg = chains + forced bundles; repeatedly, if a
     free edge has an orientation o with Pi_bg + bundle(e,o) cyclic, the other
     orientation is forced (add its bundle to Pi_bg).  Both infeasible -> No.
     Pi_bg cyclic -> No.  (Sound: every added arc is present in every acyclic Pi.)
  2. Candidates on the residual free edges:
     - TOPO  (cand C): orient e={u,v} by the topological position (in closed Pi_bg)
       of the block-departure milestones (u, i+1) vs (v, j+1); check Pi acyclic.
       Sound for Yes only if the final check passes; may say No wrongly (conjecture:
       never, for corridor-trivial R?).
     - TWOSAT (cand B): pairwise clauses vs closed background; 2-SAT.
       Unsat -> No is PROVEN sound; Sat -> Yes is the conjecture under test.
     - TWOSAT_CERT (cand B+): enumerate satisfying assignments (capped) and test
       Pi acyclicity -> fully sound & complete when it terminates; diagnostic for
       whether 2-SAT solutions include an acyclic one.

Ground truth: brute_orient (== exact_reachable, validated in exp01).
"""
from __future__ import annotations

import random
from itertools import product
from typing import Dict, List, Optional, Tuple

from tools.orient import OrientInstance, brute_orient, load_dot
from tools.recolor import Instance, Recolorability


# ----------------------------------------------------------------------------
# incremental Pi with pluggable bundle sets
# ----------------------------------------------------------------------------

class PiSolver:
    def __init__(self, inst: Instance):
        self.oi = OrientInstance(inst)
        self.inst = inst

    # -- graph helper: acyclicity of chains + bundles for chosen conflicts ----
    def acyclic(self, choice: Dict[int, str]) -> bool:
        return self.oi.pi_acyclic_partial(choice)

    def analyze(self):
        """Returns (verdict, data).  verdict in {"No", "open"}; data carries
        forced choice, free list."""
        oi = self.oi
        if not oi.pr_ok:
            return "No", None
        choice: Dict[int, str] = {}
        free: List[int] = []
        for k, c in enumerate(oi.conflicts):
            a, b = oi.usable(c)
            if not a and not b:
                return "No", None
            if a and b:
                free.append(k)
            else:
                choice[k] = "u" if a else "v"
        if not self.acyclic(choice):
            return "No", None
        # forcing closure
        changed = True
        while changed:
            changed = False
            for k in list(free):
                feas = []
                for o in "uv":
                    trial = dict(choice)
                    trial[k] = o
                    if self.acyclic(trial):
                        feas.append(o)
                if not feas:
                    return "No", None
                if len(feas) == 1:
                    choice[k] = feas[0]
                    free.remove(k)
                    changed = True
        if not self.acyclic(choice):
            return "No", None          # (unreachable: closure kept acyclicity)
        return "open", (choice, free)


def solve_topo(inst: Instance) -> bool:
    ps = PiSolver(inst)
    v, data = ps.analyze()
    if v == "No":
        return False
    choice, free = data
    if not free:
        return True
    oi = ps.oi
    pos = oi.topo_positions(choice)
    full = dict(choice)
    for k in free:
        u, vv, i, j, m = oi.conflicts[k]
        ku = (pos[(u, i + 1)], u)
        kv = (pos[(vv, j + 1)], vv)
        full[k] = "u" if ku < kv else "v"
    return oi.pi_acyclic_partial(full)


def _twosat(nvars: int, clauses) -> Optional[List[bool]]:
    """Standard 2-SAT.  Literals: +i / -i for variable i (1-based).
    Returns a satisfying assignment (list of bool, index 0..nvars-1) or None."""
    n2 = 2 * nvars
    adj = [[] for _ in range(n2)]
    radj = [[] for _ in range(n2)]

    def node(lit):
        v = abs(lit) - 1
        return 2 * v + (0 if lit > 0 else 1)

    def add_imp(a, b):
        adj[node(a)].append(node(b))
        radj[node(b)].append(node(a))

    for (a, b) in clauses:      # clause (a ∨ b)
        add_imp(-a, b)
        add_imp(-b, a)
    # Kosaraju
    order = []
    seen = [False] * n2
    for s in range(n2):
        if seen[s]:
            continue
        stack = [(s, 0)]
        seen[s] = True
        while stack:
            x, ptr = stack.pop()
            if ptr < len(adj[x]):
                stack.append((x, ptr + 1))
                y = adj[x][ptr]
                if not seen[y]:
                    seen[y] = True
                    stack.append((y, 0))
            else:
                order.append(x)
    comp = [-1] * n2
    cur = 0
    for s in reversed(order):
        if comp[s] != -1:
            continue
        stack = [s]
        comp[s] = cur
        while stack:
            x = stack.pop()
            for y in radj[x]:
                if comp[y] == -1:
                    comp[y] = cur
                    stack.append(y)
        cur += 1
    res = []
    for v in range(nvars):
        if comp[2 * v] == comp[2 * v + 1]:
            return None
        res.append(comp[2 * v] < comp[2 * v + 1])
    return res


def solve_2sat(inst: Instance, cert_cap: int = 0):
    """Returns (verdict_B, verdict_Bplus_or_None, n_free_residual).
    verdict_B: closure+pairwise-2SAT decision ("Yes"/"No").
    If cert_cap>0, verdict_Bplus enumerates up to cert_cap satisfying
    assignments looking for an acyclic one ("Yes"/"No"/"cap")."""
    ps = PiSolver(inst)
    v, data = ps.analyze()
    if v == "No":
        return "No", "No", 0
    choice, free = data
    if not free:
        return "Yes", "Yes", 0
    oi = ps.oi
    # var x_k: True <=> orientation 'u' for free[k]
    idx = {k: t + 1 for t, k in enumerate(free)}
    clauses = []
    for a in range(len(free)):
        for b in range(a + 1, len(free)):
            ka, kb = free[a], free[b]
            for oa, ob in product("uv", repeat=2):
                trial = dict(choice)
                trial[ka] = oa
                trial[kb] = ob
                if not oi.pi_acyclic_partial(trial):
                    la = idx[ka] if oa == "v" else -idx[ka]   # forbid oa∧ob
                    lb = idx[kb] if ob == "v" else -idx[kb]
                    clauses.append((la, lb))
    sol = _twosat(len(free), clauses)
    if sol is None:
        return "No", "No", len(free)
    verdict_b = "Yes"
    if cert_cap <= 0:
        return verdict_b, None, len(free)
    # B+: search satisfying assignments for an acyclic completion
    found = [False]
    count = [0]

    def clauses_ok(assign):
        for (la, lb) in clauses:
            va = assign[abs(la) - 1]
            oka = va if la > 0 else (False if va is None else not va)
            vb = assign[abs(lb) - 1]
            okb = vb if lb > 0 else (False if vb is None else not vb)
            if va is not None and vb is not None and not oka and not okb:
                return False
        return True

    def rec(t, assign):
        if found[0] or count[0] > cert_cap:
            return
        if t == len(free):
            count[0] += 1
            full = dict(choice)
            for q, k in enumerate(free):
                full[k] = "u" if assign[q] else "v"
            if oi.pi_acyclic_partial(full):
                found[0] = True
            return
        for val in (True, False):
            assign[t] = val
            if clauses_ok(assign):
                rec(t + 1, assign)
            assign[t] = None

    rec(0, [None] * len(free))
    bp = "Yes" if found[0] else ("cap" if count[0] > cert_cap else "No")
    return verdict_b, bp, len(free)
