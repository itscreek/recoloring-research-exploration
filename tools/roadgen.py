"""Role-based generator of single-short-spine multitrees and instances.

Constructs R *by road geometry* (rather than random polytrees), so the
dangerous relay structures are generated densely and controllably:

  - p >= 2 entry roads (disjoint in-paths into x), each of chosen length,
    optionally carrying *side-splits*: out-chains hanging off entry cells
    (divergers leave the road there);
  - corridor x -> y (M = 1) or a saddle c (M = 0);
  - q >= 2 exit roads (disjoint out-paths from y), optionally carrying
    *side-entrances*: in-chains merging into exit cells (side-entrants join
    the road there) -- with a bias for the FIRST exit cell, the relay that
    broke the Arrival Lemma;
  - side structure may branch once (out-trees above / in-trees below).

The token sampler then places tokens BY ROLE:
  crosser(entry i, exit o, depths)      -- free pairs = different i and o;
  diverger(road i, side chain)          -- the R_test relay piece;
  side-entrant(exit o via in-chain)     -- the Arrival-Lemma killer;
  road-parker / exit-parker             -- same-road convoy structure;
  start-plug / end-plug (at x or y)     -- corridor plugs;
and G is sampled with a strong bias toward conflicting pairs.

Single-short-spinedness of every generated R is asserted via tools.orient.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from tools.orient import diagonal, spines
from tools.recolor import Instance, Recolorability


@dataclass
class RoadMeta:
    x: int = -1
    y: int = -1
    # entry road = list of colors, index 0 = adjacent to x, increasing = deeper
    entry_roads: List[List[int]] = field(default_factory=list)
    # exit road = list of colors, index 0 = adjacent to y (first exit cell)
    exit_roads: List[List[int]] = field(default_factory=list)
    # side-splits: (road_idx, cell_depth, out-chain colors, parent 'entry')
    side_out: List[Tuple[int, int, List[int]]] = field(default_factory=list)
    # side-entrances: (exit_road_idx, cell_depth, in-chain colors: [furthest..nearest])
    side_in: List[Tuple[int, int, List[int]]] = field(default_factory=list)


def build_road_R(rng: random.Random, *, saddle: bool, p: int, q: int,
                 entry_len_max: int = 3, exit_len_max: int = 3,
                 n_side_out: int = 1, n_side_in: int = 1,
                 side_len_max: int = 2,
                 first_exit_bias: float = 0.7
                 ) -> Tuple[Recolorability, RoadMeta]:
    meta = RoadMeta()
    arcs: List[Tuple[int, int]] = []
    nxt = 0

    def new() -> int:
        nonlocal nxt
        nxt += 1
        return nxt - 1

    meta.x = new()
    meta.y = meta.x if saddle else new()
    if not saddle:
        arcs.append((meta.x, meta.y))
    for _ in range(p):
        L = rng.randrange(1, entry_len_max + 1)
        road = [new() for _ in range(L)]
        arcs.append((road[0], meta.x))
        for d in range(L - 1):
            arcs.append((road[d + 1], road[d]))
        meta.entry_roads.append(road)
    for _ in range(q):
        L = rng.randrange(1, exit_len_max + 1)
        road = [new() for _ in range(L)]
        arcs.append((meta.y, road[0]))
        for d in range(L - 1):
            arcs.append((road[d], road[d + 1]))
        meta.exit_roads.append(road)
    for _ in range(n_side_out):
        ri = rng.randrange(p)
        road = meta.entry_roads[ri]
        depth = 0 if rng.random() < 0.7 else rng.randrange(len(road))
        L = rng.randrange(1, side_len_max + 1)
        chain = [new() for _ in range(L)]
        arcs.append((road[depth], chain[0]))
        for d in range(L - 1):
            arcs.append((chain[d], chain[d + 1]))
        meta.side_out.append((ri, depth, chain))
    for _ in range(n_side_in):
        ri = rng.randrange(q)
        road = meta.exit_roads[ri]
        depth = 0 if rng.random() < first_exit_bias \
            else rng.randrange(len(road))
        L = rng.randrange(1, side_len_max + 1)
        chain = [new() for _ in range(L)]          # chain[-1] -> exit cell
        arcs.append((chain[-1], road[depth]))
        for d in range(L - 1):
            arcs.append((chain[d], chain[d + 1]))
        meta.side_in.append((ri, depth, chain))
    R = Recolorability(nxt, arcs)
    sp = spines(R)
    assert sp == [(meta.x, meta.y)], (sp, meta)
    return R, meta


# ----------------------------------------------------------------------------
# role-based token paths
# ----------------------------------------------------------------------------

def sample_token(R: Recolorability, meta: RoadMeta, rng: random.Random,
                 role: str) -> Optional[Tuple[int, int]]:
    """Return (alpha, beta) for one token of the given role, or None if the
    geometry lacks the needed structure."""
    ER, XR = meta.entry_roads, meta.exit_roads
    x, y = meta.x, meta.y

    def entry_start(ri: int) -> int:
        road = ER[ri]
        return road[rng.randrange(len(road))]

    if role == "crosser":
        ri, ro = rng.randrange(len(ER)), rng.randrange(len(XR))
        road = XR[ro]
        return entry_start(ri), road[rng.randrange(len(road))]
    if role == "end_plug":
        ri = rng.randrange(len(ER))
        return entry_start(ri), (y if rng.random() < 0.5 else x)
    if role == "start_plug":
        ro = rng.randrange(len(XR))
        road = XR[ro]
        s = y if (rng.random() < 0.5 or meta.x == meta.y) else x
        return s, road[rng.randrange(len(road))]
    if role == "diverger":
        if not meta.side_out:
            return None
        ri, depth, chain = meta.side_out[rng.randrange(len(meta.side_out))]
        road = ER[ri]
        s = road[rng.randrange(depth, len(road))]
        return s, chain[rng.randrange(len(chain))]
    if role == "entrant":
        if not meta.side_in:
            return None
        ro, depth, chain = meta.side_in[rng.randrange(len(meta.side_in))]
        road = XR[ro]
        s = chain[rng.randrange(len(chain))]
        return s, road[rng.randrange(depth, len(road))]
    if role == "road_parker":
        ri = rng.randrange(len(ER))
        road = ER[ri]
        if len(road) < 2:
            return None
        i = rng.randrange(1, len(road))          # deeper
        j = rng.randrange(0, i)                  # shallower (nearer x)
        return road[i], road[j]
    if role == "exit_parker":
        ro = rng.randrange(len(XR))
        road = XR[ro]
        if len(road) < 2:
            return None
        i = rng.randrange(0, len(road) - 1)
        j = rng.randrange(i + 1, len(road))
        return road[i], road[j]
    raise ValueError(role)


ROLE_WEIGHTS = [
    ("crosser", 5.0), ("diverger", 1.6), ("entrant", 1.6),
    ("road_parker", 1.0), ("exit_parker", 1.0),
    ("end_plug", 0.7), ("start_plug", 0.7),
]


def _edges_gnp(toks, paths, rng, p_conf, p_extra):
    n = len(toks)
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            if toks[u][0] == toks[v][0] or toks[u][1] == toks[v][1]:
                continue                     # properness at endpoints
            d = diagonal(paths[u], paths[v])
            if rng.random() < (p_conf if d is not None else p_extra):
                edges.append((u, v))
    return edges


def _edges_chain(toks, paths, rng, p_extra, tree: bool):
    """G grown as a conflict-path (or conflict-tree): consecutive tokens are
    connected preferentially through CONFLICTING pairs, producing the long
    forced chains that make webs deep."""
    n = len(toks)
    order = list(range(n))
    rng.shuffle(order)
    edges = []
    placed = [order[0]]

    def ok(u, v):
        return toks[u][0] != toks[v][0] and toks[u][1] != toks[v][1]

    for w in order[1:]:
        anchors = list(placed) if tree else [placed[-1]]
        rng.shuffle(anchors)
        conf = [a for a in anchors if ok(a, w)
                and diagonal(paths[a], paths[w]) is not None]
        any_ok = [a for a in anchors if ok(a, w)]
        pool = conf or any_ok
        if pool:
            edges.append((min(pool[0], w), max(pool[0], w)))
        placed.append(w)
    for u in range(n):
        for v in range(u + 1, n):
            if (u, v) in edges or not ok(u, v):
                continue
            d = diagonal(paths[u], paths[v])
            if d is not None and rng.random() < p_extra:
                edges.append((u, v))
    return edges


def sample_instance(R: Recolorability, meta: RoadMeta, rng: random.Random,
                    n_tokens: int, p_conf: float = 0.8,
                    p_extra: float = 0.08, want_free: int = 1,
                    tries: int = 60, g_mode: str = "gnp"
                    ) -> Optional[Instance]:
    """Sample role-typed tokens + conflict-biased proper G.  Retries until
    the instance has >= want_free free pairs (0 to disable).
    g_mode: 'gnp' | 'chain' | 'tree'."""
    roles, wts = zip(*ROLE_WEIGHTS)
    best = None
    for _ in range(tries):
        toks: List[Tuple[int, int]] = []
        while len(toks) < n_tokens:
            role = rng.choices(roles, weights=wts)[0]
            t = sample_token(R, meta, rng, role)
            if t is not None:
                toks.append(t)
        alpha = [t[0] for t in toks]
        beta = [t[1] for t in toks]
        paths = [R.path(a, b) for a, b in toks]
        assert all(p is not None for p in paths)
        if g_mode == "gnp":
            edges = _edges_gnp(toks, paths, rng, p_conf, p_extra)
        else:
            edges = _edges_chain(toks, paths, rng,
                                 p_extra=0.18, tree=(g_mode == "tree"))
        inst = Instance(n_tokens, edges, alpha, beta, R)
        from tools.orient import OrientInstance
        oi = OrientInstance(inst)
        nfree = sum(1 for c in oi.conflicts if oi.usable(c) == (True, True))
        if nfree >= want_free:
            return inst
        if best is None:
            best = inst
    return best


# ----------------------------------------------------------------------------
# the R_test motif family: randomized relay chains around a free pair
# ----------------------------------------------------------------------------

def motif_instance(R: Recolorability, meta: RoadMeta, rng: random.Random,
                   n_extra: int = 2) -> Optional[Instance]:
    """Randomized R_test-style relay around a free pair {s,t}.

    Verified relay mechanics (R_test, results02/03): the web of a deep
    visitor w reaches T(s) of a free-pair member via
        T(s) -> A(f)          same-exit handoff (s exits deeper than f)
        A(f) -> d's chain     f front-leads the diverger d at the depth-0
                              road cell (block = {ER[ke][0]})
        d's chain -> w chain  d side-leads the deeper crosser w
    so it needs: a relay entry road ke with a depth-0 side split and
    length >= 3 (w strictly below d strictly below ER[ke][0]); exit roads of
    length >= 2 so s,t exit strictly deeper than f_s,f_t.  One relay chain
    strands one member; wiring both members (shared road, as in R_test, or
    two separate relay roads) strands the pair -> unsafe Dep-minimal w."""
    ER, XR = meta.entry_roads, meta.exit_roads
    if len(ER) < 2 or len(XR) < 2:
        return None
    deep_exits = [o for o in range(len(XR)) if len(XR[o]) >= 2]
    if len(deep_exits) < 2:
        return None
    oi_, oj = rng.sample(deep_exits, 2)
    relay_roads = [(ri, chain) for (ri, depth, chain) in meta.side_out
                   if depth == 0 and len(ER[ri]) >= 3]
    if not relay_roads:
        return None

    toks: List[Tuple[int, int]] = []
    edges_n: List[Tuple[int, int]] = []

    def add(tok):
        toks.append(tok)
        return len(toks) - 1

    def deep_exit_cell(o):
        road = XR[o]
        d = 1 if rng.random() < 0.6 else rng.randrange(1, len(road))
        return road[d]

    # free pair s, t: different entries, different exits, deep exits
    ei, ej = rng.sample(range(len(ER)), 2)
    s = add((ER[ei][rng.randrange(len(ER[ei]))], deep_exit_cell(oi_)))
    t = add((ER[ej][rng.randrange(len(ER[ej]))], deep_exit_cell(oj)))
    edges_n.append((s, t))

    def relay(member: int, out_exit: int) -> None:
        """Attach f (same-exit shallower partner), d (diverger), w (deep
        visitor) stranding `member` at y."""
        ke, chain = relay_roads[rng.randrange(len(relay_roads))]
        road = ER[ke]
        f = add((road[0], XR[out_exit][0]))
        edges_n.append((member, f))
        dd = rng.randrange(1, len(road) - 1)
        d = add((road[dd], chain[rng.randrange(len(chain))]))
        edges_n.append((d, f))
        wst = rng.randrange(dd + 1, len(road))
        w_exit = rng.choice(deep_exits + list(range(len(XR))))
        w = add((road[wst], XR[w_exit][rng.randrange(len(XR[w_exit]))]))
        edges_n.append((w, d))

    # strand both members: shared relay (one d, one w, two f's) or separate
    if rng.random() < 0.6:
        ke, chain = relay_roads[rng.randrange(len(relay_roads))]
        road = ER[ke]
        f_s = add((road[0], XR[oi_][0]))
        f_t = add((road[0], XR[oj][0]))
        edges_n += [(s, f_s), (t, f_t)]
        dd = rng.randrange(1, len(road) - 1)
        d = add((road[dd], chain[rng.randrange(len(chain))]))
        edges_n += [(d, f_s), (d, f_t)]
        wst = rng.randrange(dd + 1, len(road))
        w_exit = rng.randrange(len(XR))
        w = add((road[wst], XR[w_exit][rng.randrange(len(XR[w_exit]))]))
        edges_n.append((w, d))
    else:
        relay(s, oi_)
        relay(t, oj)

    # core-inflating entrant exit-leaders on the stranded pair: a side-entrant
    # z' entering member's exit road at depth <= member's end and ending
    # STRICTLY deeper leads the member -> bundle arc into Dep(member) whose
    # ancestry (z' chain + z's own front leaders) lies outside the strander's
    # web.  This is the exact gap geometry for L1-WM.
    def entrant_leader(member: int, o: int) -> None:
        m_end_depth = XR[o].index(toks[member][1])
        cands = [(ro, depth, chain) for (ro, depth, chain) in meta.side_in
                 if ro == o and depth <= m_end_depth
                 and len(XR[o]) > m_end_depth + 1]
        if not cands:
            return
        ro, depth, chain = cands[rng.randrange(len(cands))]
        zs = rng.randrange(len(chain))
        z_end_depth = rng.randrange(m_end_depth + 1, len(XR[o]))
        z = add((chain[zs], XR[o][z_end_depth]))
        edges_n.append((member, z))
        r = rng.random()
        if r < 0.4 and zs >= 1 and len(XR[o]) > z_end_depth + 1:
            # a front entrant leading z on its in-chain (ends deeper still)
            z2 = add((chain[rng.randrange(zs, len(chain))],
                      XR[o][rng.randrange(z_end_depth + 1, len(XR[o]))]))
            edges_n.append((z, z2))
        elif r < 0.8 and len(XR[o]) > z_end_depth + 1:
            # a VISITOR leading the entrant: crosser exiting deeper on the
            # same road, adjacent to z only -> Dep(v') enters W(member)
            # through the entrant relay (the Dep-minimality-killing nesting)
            ei2 = rng.randrange(len(ER))
            v2 = add((ER[ei2][rng.randrange(len(ER[ei2]))],
                      XR[o][rng.randrange(z_end_depth + 1, len(XR[o]))]))
            edges_n.append((z, v2))

    if rng.random() < 0.75:
        entrant_leader(s, oi_)
    if rng.random() < 0.75:
        entrant_leader(t, oj)

    # extras by role, attached preferentially through conflicts
    paths = [R.path(a, b) for a, b in toks]
    roles, wts = zip(*ROLE_WEIGHTS)
    for _ in range(n_extra):
        for _try in range(20):
            role = rng.choices(roles, weights=wts)[0]
            tk = sample_token(R, meta, rng, role)
            if tk is None:
                continue
            pw = R.path(*tk)
            anchors = [a for a in range(len(toks))
                       if toks[a][0] != tk[0] and toks[a][1] != tk[1]]
            rng.shuffle(anchors)
            conf = [a for a in anchors if diagonal(paths[a], pw) is not None]
            if conf:
                w2 = add(tk)
                paths.append(pw)
                edges_n.append((conf[0], w2))
                if len(conf) > 1 and rng.random() < 0.5:
                    edges_n.append((conf[1], w2))
                break
    # drop improper pairs (same alpha or beta on an edge), dedup
    edges = sorted({(min(u, v), max(u, v)) for (u, v) in edges_n
                    if toks[u][0] != toks[v][0] and toks[u][1] != toks[v][1]})
    alpha = [tk[0] for tk in toks]
    beta = [tk[1] for tk in toks]
    return Instance(len(toks), edges, alpha, beta, R)
