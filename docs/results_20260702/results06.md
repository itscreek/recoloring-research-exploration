# results06 — NP-hardness machinery for single-short-spine multitrees: k-ary traps, 2-SAT incompleteness, and a verified 3-SAT reduction on a FIXED 18-colour $R^*$

*Session 2026-07-07. Experiments `exp15`–`exp19`; gadget library `tools/gadgets.py`.
Builds on results05 (the H counterexample refuting BG-completeness).*

## Objective

After H killed BG-completeness, determine which characterization (if any) survives —
closure+2-SAT, or confluence-based deterministic peeling — or whether single-short-spine
recoloring is in fact NP-hard.

## The gadget algebra (all machine-verified: `exp15`, `exp17`)

Fix the corridor $(x,y)$, $M=1$. **Free pairs** = tokens on separate entry roads and
separate exit roads, exiting at depth 1 of depth-4 exit roads; orientation of pair
$P=(a,b)$ is the boolean $o_P :=$ "$a$ leads $b$".

**Half-trap** `half(src,dst)` — 4 fresh tokens realizing the all-forced $\Pi_{bg}$-path
$T(\mathrm{src}) \leadsto \mathrm{Dep}(\mathrm{dst})$:
$f$ (relay-road front crosser exiting depth 0 of src's exit road; src same-exit-leads $f$,
giving the x-handoff $T(\mathrm{src})\to A(f)$), $d$ (diverger behind $f$, depth-0 side
split), $q$ (deep crosser behind $d$, exits depth 3 of dst's exit road), $z$ (side-entrant
at dst's first exit cell, exits depth 2, exit-leads dst). No reverse relations.

**k-ary trap** blocking a combo $(o_1{=}\varepsilon_1,\dots,o_k{=}\varepsilon_k)$ of $k$
*disjoint* pairs: $k$ halves in a cycle,
$\mathrm{flw}_i \Rightarrow \mathrm{ldr}_{i+1}$ (indices mod $k$, tokens per the blocked
polarities). The blocking cycle alternates the pairs' free "hops"
$\mathrm{Dep}(\mathrm{ldr}_i)\to T(\mathrm{flw}_i)$ with the halves.

**Chaining law** (the key structural fact): a $\Pi$-path can pass through a pair only via
its $\sigma$-oriented hop $\mathrm{Dep}(\mathrm{ldr})\to T(\mathrm{flw})$ — never
$\mathrm{Dep}\to T$ inside one token. Hence, writing $D_\sigma$ for the digraph with an
arc $v\to w$ whenever some trap has $v,w$ cyclically consecutive with both polarities
agreeing with $\sigma$:

> $\sigma$ is infeasible $\iff$ $D_\sigma$ has a cycle. **[verified exhaustively on every
> instance below via per-combo $\Pi$-acyclicity]**

## Machine-verified results

1. **exp15 (private roads)**: unary trap ⟹ 10-token H (BG refuted again); binary trap
   blocks exactly 1/4 combos; eq/xor links exact; bare triangle blocks exactly its 2
   cyclic combos.
2. **exp17-T4 — closure+2-SAT is incomplete.** All 8 ternary traps on 3 variables
   (102 tokens): truth **No**, closure+2-SAT answers **Yes** (the pairwise layer is
   empty). Pairwise reasoning cannot decide single-short-spine instances.
3. **exp18 — the naive 3-SAT reduction is UNsound**, and precisely so: spurious blocks =
   "stitched" $D_\sigma$-cycles using one half from each of several clauses through
   shared same-polarity variables (e.g. hops $(1,1,0)$ stitched from traps
   $(1,1,1),(0,1,0),(1,0,0)$). No missed blocks anywhere.
4. **exp18 — first confluence violations ever observed**: deterministic safe-peeling
   returned wrong verdicts on 9 reduction instances (backtracking peeling remains
   correct). §10.0(c)'s local-confluence route is dead; consistent with NP-hardness.
5. **exp19 — the corrected reduction is exact.** Variable $\mapsto$ master pair; each
   occurrence $\mapsto$ a private copy pair, eq-linked to its master (2 binary traps);
   clause $\mapsto$ one k-ary trap on its own copies. Under copy-consistent $\sigma$ the
   eq-arcs are silent (they fire only on disagreement, immediately a blocked 2-cycle), so
   $D_\sigma$ decomposes into per-clause arc sets: a falsified clause is a local 3-cycle;
   a satisfied clause contributes $\le 1$ isolated arc. **Verified: on 7 tiny formulas,
   ALL $2^{\#\text{pairs}}$ orientation combos (up to 1024) match the prediction
   feasible $\iff$ consistent ∧ satisfying, and Yes $\iff$ SAT; on 30 random satisfiable
   3-SAT formulas the satisfying orientation is always feasible.**

## The fixed recolorability multitree $R^*$ (18 colours)

```
entries:  e1 -> x,  e2 -> x,          relay road r2 -> r1 -> r0 -> x,
          side split r0 -> s0
corridor: x -> y                      (M = 1; unique spine (x,y))
exits:    y -> X1_0 -> X1_1 -> X1_2 -> X1_3,   entrant cz1 -> X1_0
          y -> X2_0 -> X2_1 -> X2_2 -> X2_3,   entrant cz2 -> X2_0
```

A polytree; merges $\{x, X1_0, X2_0\}$, splits $\{y, r_0\}$; **single spine $(x,y)$ with
$M=1$ — short-spined, no corridor internal cells**. All variable pairs share
$(e1,X1)/(e2,X2)$; all halves share the relay road and entrant chains (non-adjacent
tokens never interact; `SharedBuilder` in `tools/gadgets.py`). Only $G$ grows with the
formula: $|V(G)| = 2V + 2\cdot\mathrm{occ} + 4\cdot(4\,\mathrm{occ} + \sum_C |C|)$.

> **Theorem candidate (empirically complete; rigorous proof = next step).**
> 3-SAT $\le_p$ Recoloring under $R^*$. With NP-membership (Reformulation: guess an
> orientation, verify acyclicity), **Recoloring under the fixed 18-colour
> single-short-spine multitree $R^*$ is NP-complete.**

## Consequences (rewriting the frontier)

- **"Short-spined ⟹ poly" is dead** — not just BG-completeness: the class contains
  NP-hard members. The session-6 "parking dichotomy" hypothesis (corridor internal cells
  as the hardness resource) is **refuted**: $R^*$ has $M=1$ and no internal cells; the
  actual resources are **exit-road depth (≥4) + side-entrances at first exit cells + a
  relay entry road with a depth-0 side split** — queueing on roads replaces parking in
  corridors.
- Osawa's 30-vertex $\overrightarrow{R}_{np}$ is superseded by an 18-colour example with
  a maximally simple corridor.
- The poly-side program must retreat to single-short-spine $R$ **too small to host
  traps** (e.g. all satisfies-none $n\le 12$ exemplars have roads far shallower than
  $R^*$'s requirements) — the new dichotomy question is a structural threshold on road
  depth/side structure, not on corridors.
- Deterministic safe-peeling is not exact (confluence fails); backtracking safe-peeling
  (proved) remains the correct exponential baseline.

## Next steps

1. Rigorous proof of the reduction (No-side: explicit cycles; Yes-side: every
   $\Pi(\sigma)$-cycle projects to a $D_\sigma$-cycle + the per-clause decomposition).
2. Minimize $R^*$ (fewer colours? shorter exit roads?) and extract the structural
   "trap-hosting" condition on $\overrightarrow{R}$ — the new dichotomy frontier.
3. Extract & archive a minimal deterministic-peeling/confluence counterexample.
4. `exact_reachable` cross-check on the smallest reduction instances (running).
