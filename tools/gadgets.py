"""Compositional gadget algebra for single-short-spine hardness constructions.

Everything is built around one primitive, the **half-trap** `half(src, dst)`:
a 4-token all-forced relay realizing the background path

    T(src) --> A(f) --> (d @ r0) --> (q @ r1) -->chain--> Dep(q)
           -->exit-chain--> (z @ dst_d1) --> Dep(dst)

i.e. `T(src) leadsto Dep(dst)` in Pi_bg, with no reverse relations:
  f  = front crosser on a fresh relay road, exits at depth 0 of src's exit
       road (src same-exit-deeper-leads f: the x-handoff T(src)->A(f));
  d  = diverger behind f (depth-0 side split);
  q  = deep crosser behind d, exits at depth 3 of dst's exit road;
  z  = side-entrant at dst's first exit cell, exits depth 2 (exit-leads dst).

Free pairs are tokens on private length-1 entry roads and private length-4
exit roads (exit depth 1), so their T-sides carry no accidental leaders.

Constraint semantics (all verified by `exp15`):
  unary  block of "a leads b":     half(b, a)
         (cycle: Dep(a)->T(b) [free arc] + T(b) leadsto Dep(a))
  binary block of (a->b) & (c->d) for DISJOINT pairs {a,b},{c,d}:
         half(b, c) + half(d, a)
  eq/xor links between pairs: two binary blocks
  NAE:   a triangle of pairwise-free tokens forbids exactly its two cyclic
         orientations (the essential Pi-cycles of exp05)

NEVER place a half between partners of the same pair unless a unary block is
intended, and never between two tokens of one triangle (it degenerates to a
unary block through the third pair's arcs).
"""
from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Tuple

from tools.orient import OrientInstance, spines
from tools.recolor import Instance, Recolorability


class Builder:
    def __init__(self):
        self.names: List[str] = []
        self.arcs: List[Tuple[int, int]] = []
        self.x = self._col("x")
        self.y = self._col("y")
        self._arc(self.x, self.y)
        self.tok_alpha: List[int] = []
        self.tok_beta: List[int] = []
        self.tok_name: List[str] = []
        self.edges: List[Tuple[int, int]] = []
        self.exit_road: Dict[int, List[int]] = {}   # token -> its exit road
        self.pairs: List[Tuple[int, int]] = []      # designated free pairs
        self.halves: List[Tuple[int, int]] = []     # (src,dst) for the record

    # ---- colors / roads ---------------------------------------------------
    def _col(self, nm: str) -> int:
        self.names.append(nm)
        return len(self.names) - 1

    def _arc(self, a: int, b: int) -> None:
        self.arcs.append((a, b))

    def _entry_road(self, tag: str, length: int) -> List[int]:
        """cells[0] adjacent to x; cells[i+1] -> cells[i]."""
        cells = [self._col(f"{tag}_{i}") for i in range(length)]
        self._arc(cells[0], self.x)
        for i in range(length - 1):
            self._arc(cells[i + 1], cells[i])
        return cells

    def _exit_road(self, tag: str, length: int) -> List[int]:
        """cells[0] adjacent to y."""
        cells = [self._col(f"{tag}_{i}") for i in range(length)]
        self._arc(self.y, cells[0])
        for i in range(length - 1):
            self._arc(cells[i], cells[i + 1])
        return cells

    def _token(self, nm: str, a: int, b: int) -> int:
        self.tok_alpha.append(a)
        self.tok_beta.append(b)
        self.tok_name.append(nm)
        return len(self.tok_alpha) - 1

    def _edge(self, u: int, v: int) -> None:
        assert self.tok_alpha[u] != self.tok_alpha[v]
        assert self.tok_beta[u] != self.tok_beta[v]
        self.edges.append((u, v))

    # ---- public gadgets ----------------------------------------------------
    def free_token(self, nm: str) -> int:
        e = self._entry_road(f"e{nm}", 1)
        xr = self._exit_road(f"X{nm}", 4)
        t = self._token(nm, e[0], xr[1])
        self.exit_road[t] = xr
        return t

    def free_pair(self, nm: str) -> Tuple[int, int]:
        a = self.free_token(f"{nm}a")
        b = self.free_token(f"{nm}b")
        self._edge(a, b)
        self.pairs.append((a, b))
        return a, b

    def triangle(self, nm: str) -> Tuple[int, int, int]:
        a = self.free_token(f"{nm}1")
        b = self.free_token(f"{nm}2")
        c = self.free_token(f"{nm}3")
        for u, v in ((a, b), (b, c), (c, a)):
            self._edge(u, v)
            self.pairs.append((u, v))
        return a, b, c

    def half(self, src: int, dst: int) -> None:
        """Install the bg-path T(src) leadsto Dep(dst)."""
        k = len(self.halves)
        self.halves.append((src, dst))
        r = self._entry_road(f"r{k}", 3)
        s0 = self._col(f"s{k}_0")
        self._arc(r[0], s0)                          # depth-0 side split
        src_x = self.exit_road[src]
        dst_x = self.exit_road[dst]
        cz = self._col(f"cz{k}")
        self._arc(cz, dst_x[0])                      # entrant chain
        f = self._token(f"f{k}", r[0], src_x[0])
        d = self._token(f"d{k}", r[1], s0)
        q = self._token(f"q{k}", r[2], dst_x[3])
        z = self._token(f"z{k}", cz, dst_x[2])
        self._edge(src, f)
        self._edge(f, d)
        self._edge(d, q)
        self._edge(q, z)
        self._edge(z, dst)

    def block_unary(self, leader: int, follower: int) -> None:
        """Forbid 'leader leads follower' (a free pair)."""
        self.half(follower, leader)

    def block_binary(self, o1: Tuple[int, int], o2: Tuple[int, int]) -> None:
        """Forbid (o1 & o2), oi = (leader, follower) of two DISJOINT pairs."""
        (a, b), (c, d) = o1, o2
        assert len({a, b, c, d}) == 4
        self.half(b, c)
        self.half(d, a)

    def link_eq(self, P: Tuple[int, int], Q: Tuple[int, int],
                flip: bool = False) -> None:
        """orient(P) == orient(Q) (or != if flip).  orient((a,b)) := a leads b."""
        (a, b), (c, d) = P, Q
        if flip:
            c, d = d, c
        self.block_binary((a, b), (d, c))
        self.block_binary((b, a), (c, d))

    # ---- build & verify ------------------------------------------------------
    def build(self) -> Tuple[Instance, Recolorability]:
        R = Recolorability(len(self.names), self.arcs)
        sp = spines(R)
        assert sp == [(self.x, self.y)], sp
        inst = Instance(len(self.tok_alpha), self.edges,
                        self.tok_alpha, self.tok_beta, R)
        assert inst.is_proper(inst.alpha) and inst.is_proper(inst.beta)
        return inst, R

    def pin_choice(self, inst: Instance, assign: List[bool]
                   ) -> Optional[bool]:
        """Pi-acyclicity for one full assignment (True = 'a leads b')."""
        oi = OrientInstance(inst)
        choice: Dict[int, str] = {}
        free_idx: Dict[frozenset, int] = {}
        for k, c in enumerate(oi.conflicts):
            u, v, *_ = c
            a, b = oi.usable(c)
            if a and b:
                free_idx[frozenset((u, v))] = k
            elif a != b:
                choice[k] = "u" if a else "v"
            else:
                return None
        for (p, q), val in zip(self.pairs, assign):
            k = free_idx[frozenset((p, q))]
            cu = oi.conflicts[k][0]
            choice[k] = "u" if (cu == p) == val else "v"
        return oi.pi_acyclic(choice)

    def combo_report(self, inst: Instance
                     ) -> Tuple[List[Tuple[str, ...]], List[Tuple[str, ...]]]:
        """Classify all orientation combos of the designated pairs by
        Pi-acyclicity.  Returns (feasible, blocked); each combo is a tuple of
        'ab' / 'ba' per designated pair.  Asserts the designated pairs are
        exactly the free conflicts and nothing is dead."""
        oi = OrientInstance(inst)
        assert oi.pr_ok
        forced: Dict[int, str] = {}
        free_idx: Dict[frozenset, int] = {}
        for k, c in enumerate(oi.conflicts):
            u, v, *_ = c
            a, b = oi.usable(c)
            assert a or b, f"dead edge {self.tok_name[u]},{self.tok_name[v]}"
            if a and b:
                free_idx[frozenset((u, v))] = k
            else:
                forced[k] = "u" if a else "v"
        assert set(free_idx) == {frozenset(p) for p in self.pairs}, (
            "designated pairs != free conflicts",
            [(self.tok_name[u], self.tok_name[v])
             for s in free_idx for u, v in [tuple(s)]],
        )
        feasible, blocked = [], []
        for combo in product("ab", repeat=len(self.pairs)):
            choice = dict(forced)
            for (p, q), o in zip(self.pairs, combo):
                k = free_idx[frozenset((p, q))]
                cu = oi.conflicts[k][0]
                lead_first = (o == "a")
                choice[k] = ("u" if (cu == p) == lead_first else "v")
            tag = tuple(
                f"{self.tok_name[p]}>{self.tok_name[q]}" if o == "a"
                else f"{self.tok_name[q]}>{self.tok_name[p]}"
                for (p, q), o in zip(self.pairs, combo))
            (feasible if oi.pi_acyclic(choice) else blocked).append(tag)
        return feasible, blocked


class SharedBuilder(Builder):
    """Builder over the FIXED 18-colour multitree R*:

        entries:  e1 -> x,  e2 -> x,  relay road r2 -> r1 -> r0 -> x with
                  side split r0 -> s0
        corridor: x -> y
        exits:    y -> X1_0 -> X1_1 -> X1_2 -> X1_3   (entrant cz1 -> X1_0)
                  y -> X2_0 -> ... -> X2_3            (entrant cz2 -> X2_0)

    All variable pairs share (e1, X1) / (e2, X2); all halves share the relay
    road and the entrant chains.  R* is independent of the formula: only G
    grows.  Non-adjacent tokens never interact, so gadget semantics are
    unchanged (verified in exp18)."""

    def __init__(self):
        super().__init__()
        self.e1 = self._entry_road("e1", 1)
        self.e2 = self._entry_road("e2", 1)
        self.relay = self._entry_road("r", 3)
        self.s0 = self._col("s0")
        self._arc(self.relay[0], self.s0)
        self.X1 = self._exit_road("X1", 4)
        self.X2 = self._exit_road("X2", 4)
        self.cz = {}
        for tag, xr in (("cz1", self.X1), ("cz2", self.X2)):
            c = self._col(tag)
            self._arc(c, xr[0])
            self.cz[id(xr)] = c

    def free_pair(self, nm: str) -> Tuple[int, int]:
        a = self._token(f"{nm}a", self.e1[0], self.X1[1])
        b = self._token(f"{nm}b", self.e2[0], self.X2[1])
        self.exit_road[a] = self.X1
        self.exit_road[b] = self.X2
        self._edge(a, b)
        self.pairs.append((a, b))
        return a, b

    def half(self, src: int, dst: int) -> None:
        k = len(self.halves)
        self.halves.append((src, dst))
        r = self.relay
        src_x = self.exit_road[src]
        dst_x = self.exit_road[dst]
        f = self._token(f"f{k}", r[0], src_x[0])
        d = self._token(f"d{k}", r[1], self.s0)
        q = self._token(f"q{k}", r[2], dst_x[3])
        z = self._token(f"z{k}", self.cz[id(dst_x)], dst_x[2])
        self._edge(src, f)
        self._edge(f, d)
        self._edge(d, q)
        self._edge(q, z)
        self._edge(z, dst)
