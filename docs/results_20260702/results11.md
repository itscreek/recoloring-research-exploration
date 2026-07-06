# results11 — The escape-orientation analysis on others_215/217: why the two half-hosting exemplars still (apparently) satisfy BG-completeness

*Session 2026-07-07 (continued). Experiment `exp24_others215_attack.py`; hand
verification of the 4-token chain-relay instance (scratch `o215_c4.py`).*

## Objective

others_215/217 ($n=12$, single saddle $(11,11)$, arc-reversals of each other) are the
only satisfies-none exemplars hosting a half-gadget (results10). Determine whether a
bg-invisible No (BG-counterexample) can be composed on them.

## Findings

### 1. Both conditional polarities exist on others_215 [machine-verified]

- **1-segments** (fired by $a{>}b$ hops): the SaddleV3-style half
  $A(b)\to(g{=}(10{\to}7))\to(m{=}(4{\to}x))\leadsto\mathrm{Dep}(\cdot)$ off the deep
  entry road $[1,10,4]$ with its depth-0 side split.
- **0-segments** (fired by $b{>}a$ hops): chain-routes
  $A(a)\to\mathrm{Dep}(a)\to$ exit-queue relays, with cross-road jumps via c-handoffs
  $\mathrm{Dep}(t{=}(1{\to}2))\to A(w{=}(4{\to}x))$ and leak-free 0-road deliveries via
  the entrant $z=(6{\to}9)$. A 4-token $C_4$ instance
  ($a_i{=}(5{\to}\cdot)$, $b_i{=}(1{\to}\cdot)$, pair edges + relay edges) realizes a
  conditional binary trap blocking exactly the all-$b$-leads combo — **verified**
  (combo table: 3 feasible, 1 blocked, brute=Yes).

So the results10 census logic (which implied one-sidedness) was too coarse: chain-route
segments need no side split, only exit depth.

### 2. The delivery/leak algebra pins a hard trade-off

Writing capabilities per pair position (a-side = shallow entry 5, b-side = deep entry 1):

- **0-source** (can start a 0-segment) ⟺ the token's exit depth ≥ 1 with a usable relay
  — on the 2-road: $a=(5{\to}8)$; on the 0-road: $a=(5{\to}9)$.
- **1-target** (its Dep receivable by a segment) ⟺ a *deeper leader* delivers into
  $\mathrm{Dep}(a)$ — 2-road: only $a=(5{\to}2)$ (via $m'{=}(4{\to}8)$, leak contained
  because $(5{\to}2)$'s chain dead-ends); 0-road: only $a=(5{\to}0)$ leak-free (via
  $z$), while $(5{\to}9)$ is leaky-only and $(5{\to}3)$ unreachable.
- Deliveries into 1-road-starting tokens by 1-road crossers are **dead edges** (the
  leader passes the follower's start cell); $(5{\to}\cdot)$-relays cannot be fed
  mid-path (their entry road has depth 1); the roads are too shallow (depths 3 and 2)
  for any $a$-token to be both 0-source and (leak-free) 1-target.

Hence every realizable pair is **type-A** (0-source, not 1-targetable) **xor type-B**
(1-targetable, not 0-source) — never both. ($b$-tokens: always 1-sources; 0-targets
leak-free exactly when they exit the 0-road shallow, $b=(1{\to}0)$.)

### 3. The escape orientation [proof sketch]

A pair can participate in a $D_\sigma$-cycle at $\sigma_P=1$ only if 1-targetable
(type-B), and at $\sigma_P=0$ only if 0-source-capable (type-A). Therefore the
orientation
$$\sigma^*:\quad \text{type-A pairs} \mapsto a\text{-leads},\qquad
\text{type-B pairs} \mapsto b\text{-leads}$$
supports **no** conditional cycle: under $\sigma^*$ every pair is inert. So
$\Pi(\sigma^*)$-cycles would have to be $\Pi_{bg}$-cycles — excluded by the invariant —
and every invariant-satisfying instance on others_215/217 is Yes via $\sigma^*$.

**Status: proof sketch.** The gap is completeness of the segment vocabulary (every
conditional path between pair events on this specific 12-colour $R$ is a 1-segment or a
0-segment of the catalogued shapes) — a finite, per-$R$ case analysis, machine-assistable
by enumerating Π-arc types over all path pairs of $R$ (52×52 table).

### 4. Search corroboration

`exp24` (seed systems + mutations + role-guided random sweeps, brute ground truth):
no hit (invariants ∧ No) on either exemplar in the pilot; large sweeps running.
The hand-built 12-token mixed system is *dead-edge-blocked* exactly as the algebra
predicts.

## Consequences

- The two "dangerous" exemplars are (very likely) BG-complete after all, and for a
  *structural reason*: their roads are deep enough for either segment polarity but not
  for both capabilities on one token — the escape orientation always exists.
- This suggests the general **sub-threshold theorem shape**: BG-completeness holds for a
  multitree $R$ iff no "capability-complete cycle" of pair positions exists (each pair
  position needing σ-consistent source and target capability simultaneously across a
  cyclic wiring). $R^*$'s depth-4 exit roads are exactly what grants a-tokens both
  capabilities (dst@1, z@2, m@3 *and* relay depth ≥1). The dichotomy line is a
  poly-checkable capability-cycle condition on $R$ — sharper than the results10 census.

## Next steps

1. Machine-verify the vocabulary completeness on others_215 (enumerate all Π-arc types
   over its 52² path pairs; classify conditional segments; confirm type-A/B table).
2. Turn the escape argument into the general sub-threshold theorem: define
   source/target capability per (entry-road, exit-road, depth) position from the
   usability rule; BG holds when the capability digraph on pair positions is
   "escape-orientable" (no cycle alternating 1-capable and 0-capable positions...).
3. Let the exp24 sweeps finish; add others_215/217 to the regression suite.
