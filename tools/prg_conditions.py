"""Per-SCC analysis of the conditions (CP), (CV), (NCE) on the path relation
graph of a multitree R.

Global (CP) == every SCC of the length-2-removed PRG satisfies CP locally
(same for CV via simple cycles, and NCE).  We therefore implement *local*
(per-SCC) versions and the disjunctive condition:

    (DISJ)  every nontrivial SCC S satisfies CP_local(S) OR CV_local(S)
            OR NCE_local(S).

Conjecture: (DISJ) implies greedy-decidability (strictly broader than
global CP/CV/NCE).
"""
from __future__ import annotations

from typing import List

import networkx as nx

from tools.recolor import PathRelationGraph, Recolorability


class PRGAnalyzer:
    def __init__(self, R: Recolorability):
        self.R = R
        self.prg = PathRelationGraph(R)
        self.out2 = self.prg.remove_2cycles_out()
        self.n = len(self.prg.verts)
        # SCCs of out2
        g = nx.DiGraph()
        g.add_nodes_from(range(self.n))
        for i in range(self.n):
            for j in self.out2[i]:
                g.add_edge(i, j)
        self.g2 = g
        self.scc = list(nx.strongly_connected_components(g))
        self.scc_of = {}
        for idx, comp in enumerate(self.scc):
            for v in comp:
                self.scc_of[v] = idx

    # ---- helpers ----
    def A(self, i, j):
        return self.prg.is_adjacent(i, j)

    def plus(self, i):
        return self.prg.plus(i)

    def s(self, i):
        return self.prg.s(i)

    def t(self, i):
        return self.prg.t(i)

    def leq(self, c, d):
        return self.R.leq(c, d)

    # ---- CP local on SCC (matches C++ CheckConditionCPOnPath) ----
    def cp_local(self, comp_set) -> bool:
        for p1 in comp_set:
            nxt = self.plus(p1)
            for p2 in self.out2[p1]:
                if p2 not in comp_set:
                    continue
                for p0 in range(self.n):
                    # p0 -> p1 in out2 and p0 in comp
                    if p0 not in comp_set or p1 not in self.out2[p0]:
                        continue
                    cycle2 = self.A(p2, nxt)
                    persist = self.leq(self.s(nxt), self.t(p0))
                    if not cycle2 and not persist:
                        return False
        return True

    # ---- CV local on SCC (every simple cycle in S has a "good" j) ----
    def cv_local(self, comp_set) -> bool:
        sub = self.g2.subgraph(comp_set)
        for cyc in nx.simple_cycles(sub):
            m = len(cyc)
            if m < 2:
                continue
            good = False
            for i in range(m):
                p = cyc[i]
                q = cyc[(i + 1) % m]
                if not self.A(q, self.plus(p)):
                    good = True
                    break
            if not good:
                return False
        return True

    # ---- NCE local (matches C++ CheckConditionNCEOnPath) ----
    def nce_local(self, comp_set) -> bool:
        for p1 in comp_set:
            nxt = self.plus(p1)
            single_arc = False
            for p2 in self.out2[p1]:
                if not self.A(p2, nxt):
                    single_arc = True
                    break
            if not single_arc:
                continue
            sidx = self.scc_of[nxt]
            nxt_scc = self.scc[sidx]
            if len(nxt_scc) <= 1:
                continue
            for q in range(self.n):
                if nxt not in self.out2[q]:
                    continue
                if q not in nxt_scc:
                    continue
                if not self.A(q, p1):
                    return False
        return True

    # ---- aggregate ----
    def nontrivial_sccs(self):
        return [c for c in self.scc if len(c) > 1]

    def global_cp(self):
        return all(self.cp_local(c) for c in self.scc)

    def global_cv(self):
        return all(self.cv_local(c) for c in self.scc)

    def global_nce(self):
        # NCE references other SCCs; emulate C++ which only loops size>1 comps
        return all(self.nce_local(c) for c in self.scc if len(c) > 1)

    def disjunctive(self):
        """Every nontrivial SCC satisfies CP_local or CV_local or NCE_local."""
        for c in self.nontrivial_sccs():
            if not (self.cp_local(c) or self.cv_local(c) or self.nce_local(c)):
                return False
        return True

    def scc_report(self):
        rep = []
        for c in self.nontrivial_sccs():
            rep.append({
                "size": len(c),
                "CP": self.cp_local(c),
                "CV": self.cv_local(c),
                "NCE": self.nce_local(c),
            })
        return rep
