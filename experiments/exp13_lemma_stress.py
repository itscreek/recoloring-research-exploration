"""exp13: direct adversarial stress of L1 and L2 — the two open lemmas of the
single-short-spine program (results03) — on role-generated road geometry.

Unlike exp11/exp12 (verdict-level), this tests the LEMMA STATEMENTS at every
invariant-satisfying configuration with free edges reached during exploration:

  L1   some Dep-minimal visitor is safe.        (none => dump: L1 falsified)
  WEBMIN sharpening: every core-subset-minimal visitor is safe.
  L2   for EACH safe pick, the residual keeps {PR, no-dead, Pi_bg acyclic}.
       (violation => dump: L2 falsified)
  P1   Dep-minimal webs contain no foreign Dep  (proved; assert)
  P2   web prefixes are proper                  (proved; asserted in peel())

Pattern probe for the L2 proof (raw material of residual cycles):
  for each free pair {s,t}, is A(t) [resp. T(t)] a Pi_bg-ancestor of Dep(s)?
  joint with "some safe web parks s at the corresponding cell while t is
  strictly behind" — the only way a new parked arc can close a 1-alternation
  residual cycle.

End-to-end: full branch-tree verdict set (confluence) vs brute_orient.

Sources: (a) roadgen road-geometry instances (saddle and M=1, side splits and
side entrances incl. first-exit-cell bias); (b) others_1/5/9 with the exp04
typed sampler; (c) the exact R_test regression (smoke mode asserts its known
facts).

Usage: exp13_lemma_stress.py smoke | exp13_lemma_stress.py [n_R] [seed]
"""
from __future__ import annotations

import random
import sys
from collections import Counter

from experiments.exp04_saddle_search import graph_family, sample_coloring
from experiments.exp10_handcrafted import NAMES, build
from tools.orient import OrientInstance, brute_orient, load_dot, spines
from tools.peel import ImproperPrefix, PeelState, peel_tree_verdicts
from tools.recolor import Instance
from tools.roadgen import build_road_R, motif_instance, sample_instance

MAX_FREE = 10
STATE_CAP = 80          # explored states per instance
PICK_CAP = 6            # safe picks fully residual-checked per state


def check_state(st: PeelState, stats: Counter, dumps: list, tag) -> list:
    """All per-state lemma checks. Returns residual PeelStates of safe picks
    (up to PICK_CAP) for further exploration."""
    stats["states"] += 1
    if not st.free:
        return []
    dm = st.dep_minimal()
    assert dm, "bg acyclic but no Dep-minimal visitor?"
    # P1 (proved): Dep-minimal webs contain no foreign Deps
    for v in dm:
        W = st.web(v)
        for z in st.deps:
            if z != v:
                assert st.deps[z] not in W, ("P1 VIOLATION", tag, v, z)
    safe = [v for v in dm if st.is_safe(v)]
    stats["dm_total"] += len(dm)
    stats["safe_total"] += len(safe)
    stats["unsafe_dm"] += len(dm) - len(safe)
    if not safe:
        stats["L1_FAIL"] += 1
        dumps.append(("L1", tag, st.inst))
        return []
    # WEBMIN sharpening
    wm = st.web_minimal()
    stats["webmin_total"] += len(wm)
    for v in wm:
        if not st.is_safe(v):
            stats["WEBMIN_UNSAFE"] += 1
            dumps.append(("WEBMIN", tag, st.inst, v))
    if not any(v in safe for v in wm):
        stats["WEBMIN_NONE_SAFE"] += 1
        dumps.append(("WEBMIN_NONE", tag, st.inst))

    # pattern probe: ancestor relations between free partners
    parked_plan = {}
    for v in safe[:PICK_CAP]:
        W = st.web(v)
        for k in st.free:
            u1, u2, *_ = st.oi.conflicts[k]
            for s, t in ((u1, u2), (u2, u1)):
                cells = (("A", "Dep", "c"),) if st.saddle else \
                    (("A", "T", "x"), ("T", "Dep", "y"))
                for kin, kout, cell in cells:
                    s_park = st.ev[s][kin] in W and st.ev[s][kout] not in W
                    t_behind = st.ev[t][kin] not in W
                    if s_park and t_behind:
                        parked_plan.setdefault(v, []).append((s, t, cell))
                        stats["parkings"] += 1
                        # danger: old path from t's kin-event into Dep(s)?
                        if st.ev[t][kin] in st.web(s):
                            stats["PARK_BACKPATH"] += 1
                            dumps.append(("BACKPATH", tag, st.inst,
                                          (s, t, cell, v)))
    for k in st.free:
        u1, u2, *_ = st.oi.conflicts[k]
        for s, t in ((u1, u2), (u2, u1)):
            if st.ev[t]["A"] in st.web(s):
                stats["freepair_A_anc_Dep"] += 1
            if not st.saddle and st.ev[t]["T"] in st.web(s):
                stats["freepair_T_anc_Dep"] += 1

    # L2: residual invariants for each safe pick
    residuals = []
    for v in safe[:PICK_CAP]:
        try:
            res = st.residual_after(v)
        except ImproperPrefix as e:
            stats["P2_FAIL"] += 1
            dumps.append(("P2", tag, st.inst, v, str(e)))
            continue
        if not res.pr_ok:
            stats["L2_PR_FAIL"] += 1
            dumps.append(("L2-PR", tag, st.inst, v))
        elif res.dead:
            stats["L2_DEAD_FAIL"] += 1
            dumps.append(("L2-DEAD", tag, st.inst, v))
        elif not res.bg_acyclic:
            stats["L2_BG_FAIL"] += 1
            dumps.append(("L2-BG", tag, st.inst, v))
        else:
            residuals.append(res)
    return residuals


def explore_instance(inst: Instance, spine, stats: Counter, dumps: list,
                     tag) -> None:
    st0 = PeelState(inst, spine)
    gt = brute_orient(inst)
    stats["insts"] += 1
    stats["yes"] += gt
    if not st0.invariants_ok:
        assert not gt, ("necessity violated?!", tag)   # proved necessary
        stats["inv_fail_no"] += 1
        return
    # per-state lemma checks over the peel tree (BFS, capped)
    frontier = [st0]
    seen = {tuple(inst.alpha)}
    nstates = 0
    while frontier and nstates < STATE_CAP:
        st = frontier.pop()
        nstates += 1
        for res in check_state(st, stats, dumps, tag):
            key = tuple(res.inst.alpha)
            if key not in seen:
                seen.add(key)
                frontier.append(res)
    # end-to-end: branch-tree verdicts (confluence + correctness)
    verdicts, nb, capped = peel_tree_verdicts(inst, spine, branch_cap=200)
    if len(verdicts) > 1:
        stats["NON_CONFLUENT"] += 1
        dumps.append(("CONFL", tag, inst))
    if not capped and verdicts and (True in verdicts) != gt:
        stats["VERDICT_MISMATCH"] += 1
        dumps.append(("VERDICT", tag, inst, gt, verdicts))


def smoke() -> None:
    inst, idx = build(NAMES)
    R = inst.R
    sp = spines(R)[0]
    st = PeelState(inst, sp)
    assert st.invariants_ok and len(st.free) == 1
    dm = st.dep_minimal()
    names = {v: NAMES[v] for v in st.deps}
    print("visitors:", names, " dep-minimal:", [NAMES[v] for v in dm])
    ws = idx["w*"]
    assert ws in dm and not st.is_safe(ws), "w* must be Dep-minimal & unsafe"
    strand = st.stranded_pairs(st.web(ws))
    print("w* strands:", [(NAMES[a], NAMES[b], c) for a, b, c in strand])
    assert {(NAMES[a], NAMES[b]) for a, b, _ in strand} == {("v1", "v2")}
    safe = st.safe_picks()
    print("safe picks:", [NAMES[v] for v in safe])
    assert set(safe) >= {idx["v1"], idx["v2"]}
    wm = st.web_minimal()
    print("web-minimal:", [NAMES[v] for v in wm])
    assert all(st.is_safe(v) for v in wm), "WEBMIN conjecture fails on R_test"
    assert ws not in wm, "w* must not be web-minimal"
    verdicts, nb, capped = peel_tree_verdicts(inst, sp)
    assert verdicts == {True} and not capped
    print(f"branch tree: {nb} branches, all Yes.  SMOKE OK")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        smoke()
        return
    n_R = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20260706
    rng = random.Random(seed)
    stats = Counter()
    dumps: list = []

    # (a) road-geometry sweeps
    for rid in range(n_R):
        saddle = rid % 2 == 0
        R, meta = build_road_R(
            rng, saddle=saddle,
            p=rng.choice([2, 2, 3, 4]), q=rng.choice([2, 2, 3, 4]),
            entry_len_max=rng.choice([3, 3, 4]),
            exit_len_max=rng.choice([2, 3, 4]),
            n_side_out=rng.choice([1, 1, 2]),
            n_side_in=rng.choice([0, 1, 1, 2]),
            side_len_max=2)
        insts = []
        for _ in range(10):
            insts.append(sample_instance(
                R, meta, rng, n_tokens=rng.randrange(5, 10),
                p_conf=rng.choice([0.65, 0.8, 0.95]),
                want_free=rng.choice([1, 1, 2]),
                g_mode=rng.choice(["gnp", "chain", "chain", "tree", "tree"])))
        for _ in range(10):
            insts.append(motif_instance(R, meta, rng,
                                        n_extra=rng.choice([0, 1, 2, 3])))
        for inst in insts:
            if inst is None:
                continue
            oi = OrientInstance(inst)
            if not oi.pr_ok:
                continue
            nfree = sum(1 for c in oi.conflicts
                        if oi.usable(c) == (True, True))
            if nfree > MAX_FREE:
                stats["skip_free"] += 1
                continue
            explore_instance(inst, (meta.x, meta.y), stats, dumps,
                             ("road", rid))
        if (rid + 1) % 10 == 0:
            print(f"[road {rid+1}/{n_R}] {dict(stats)}", flush=True)

    # (b) others exemplars with the typed sampler
    for name, i in [("others_1", 1), ("others_5", 5), ("others_9", 9)]:
        R = load_dot(f"data/n11_none/others/others_{i}.dot")
        sp = spines(R)[0]
        for it in range(8):
            for fam, n, edges in graph_family(rng):
                col = sample_coloring(R, sp[0], n, edges, rng,
                                      p_cross=rng.choice([0.55, 0.75]),
                                      p_plug=rng.choice([0.1, 0.25]))
                if col is None:
                    continue
                inst = Instance(n, edges, col[0], col[1], R)
                oi = OrientInstance(inst)
                if not oi.pr_ok:
                    continue
                nfree = sum(1 for c in oi.conflicts
                            if oi.usable(c) == (True, True))
                if nfree > MAX_FREE:
                    continue
                explore_instance(inst, sp, stats, dumps, (name, fam))
        print(f"[{name}] {dict(stats)}", flush=True)

    print("\n== TOTAL ==", dict(stats))
    print(f"dumps: {len(dumps)}")
    for d in dumps[:15]:
        kind, tag, inst = d[0], d[1], d[2]
        print(f"-- {kind} @ {tag}: n={inst.n} edges={inst.edges}\n"
              f"   alpha={list(inst.alpha)}\n   beta ={list(inst.beta)}\n"
              f"   extra={d[3:] if len(d) > 3 else ''}\n"
              f"   R.arcs={inst.R.arcs}")
    if not dumps:
        print("NO lemma violations, no mismatches, no non-confluence.")


if __name__ == "__main__":
    main()
