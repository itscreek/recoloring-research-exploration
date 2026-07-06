# results02 — BG-completeness for short-spined multitrees: theorem candidate, massive verification, proof architecture

## Objective

Establish the first rigorous beyond-greedy polynomial class: multitrees whose spine
corridors have no internal cells ("**short-spined**": every merge⇝split pair $(x,y)$ has
$\mathrm{dist}(x,y)\le 1$). Covers all 9 satisfies-none $n=11$ polytrees and 197/238 at
$n=12$ — all of which are ¬CP∧¬NCE, hence **strictly beyond the greedy class CP∨NCE**.

## The theorem candidate

> **BG-completeness [empirical; massive verification, no counterexample].**
> Let $\overrightarrow{R}$ be a short-spined multitree, $(G,\alpha,\beta)$ an instance. Then
> $$\text{Yes} \iff \text{(PR)} \wedge \text{no conflict edge is dead} \wedge
> \Pi_{bg} := \text{chains} + \text{forced bundles is acyclic}.$$
> All three conditions are necessary for **every** multitree **[proved]** (dead edge = no
> usable orientation; forced bundles belong to every feasible orientation, so
> $\Pi_{bg}\subseteq\Pi(\sigma)$). The content is sufficiency: free-edge choices can never
> add an unavoidable obstruction. Decidable in $O(\text{poly})$ (build $\Pi_{bg}$, one
> acyclicity check) — no closure, no 2-SAT, no search.

### Evidence (cumulative this session; ground truth = `brute_orient` ≡ `exact_reachable`, validated in results01)

| test | scope | result |
|---|---|---|
| exp04 (typed sampler + candidates) | 2100 instances, others_1..8 saddle | closure+2SAT and TOPO both exact; every closure-passer was Yes |
| exp06 (bg-only vs brute) | 1951 instances: others_1..9 (incl. 2-spine others_3/4, M=1 others_9), random short-spined polytrees | **0 mismatches** |
| exp07 exhaustive $G=P_3$ | others_1: **all** 42,519 canonical instances | 0 |
| exp07 exhaustive $G=C_4$ | others_1 (344,751), others_9 (373,530), others_5 (227,251), others_3 (269,001) — **all** instances | **0** |
| exp07 sampled $C_5$ (~105k each) | others_5, others_6, others_3 | 0 |
| exp07 sampled theta (~64k each) | others_9, others_5 | 0 |
| exp05 essential-cycle scan | 66 resid≥3 instances, all assignments enumerated | essential ≥3-free-arc cycles exist (40) but **never** in a No-instance |
| exp10 handcrafted stress config | see below | bg-completeness OK; 720/720 orders |

Total: **>1.6M verified instances, 0 mismatches**, including exhaustive small-graph
coverage and deliberately dangerous geometry (side-entrance at first exit cell,
side-split at last entry cell — present in others_5..8 and covered exhaustively on
others_5/$C_4$).

## Structural lemmas [proved, straightforward]

Let $(x,y)$ be the unique spine, $W$ its corridor ($M\le1$; saddle when $x=y=c$).

1. **Roads.** No merge strictly above $x$, no split strictly below $y$ (else a second
   spine). Hence: ancestors of $x$ form vertex-disjoint directed **entry roads** (one per
   in-neighbour of $x$; each vertex above $x$ has indeg ≤ 1); descendants of $y$ form
   disjoint **exit roads** (outdeg ≤ 1 below $y$). For $M=1$: outdeg$(x)=1$, indeg$(y)=1$
   (else $(x,x)$ or $(y,y)$ would be spines) — the corridor is a clean pipe. Entry roads
   may carry **side-splits** (tokens diverging off before the corridor), exit roads
   **side-merges** (tokens entering below $y$, without crossing).
2. **Usability restated.** For a conflict pair with block $B=[s,t]$: $u$-leads usable
   $\iff t\ne\beta(u)$ (u continues past the block) $\wedge\ s\ne\alpha(v)$ (the follower
   does not start at the block start). Hence **dead $\iff$ one token's path is trapped
   inside the other's** (someone would have to overtake).
3. **Forced-direction table.** Same-entry-road adjacent pairs: the front token (start
   closer to the corridor) leads. Same-exit-road adjacent pairs: the deeper token leads;
   the shallower parks after it passes. Plug at a corridor cell: start-plug leads
   (departs before neighbours arrive), end-plug follows (neighbours pass before it
   arrives and parks). Park-in-the-way = dead.
4. **Free edges.** $\{u,v\}$ free $\iff$ both tokens fully cross the corridor and use
   different entry roads **and** different exit roads; the block is then exactly $W$.
   Two visitors sharing a road are never free; with $p$ entries and $q$ exits the free
   graph is $K_{p}\times K_{q}$-partite (for $p=q=2$: two disjoint bipartite groups, no
   triangles).
5. **Corridor-cell arcs.** Every live forced pair of corridor visitors has $c$-cell arcs
   $D(\text{leader})\to A(\text{follower})$ (and for $M=1$ both $T(\text{ldr})\to
   A(\text{flw})$ at $x$ and $\mathrm{Dep}(\text{ldr})\to T(\text{flw})$ at $y$) — an
   **interval precedence** in $\Pi_{bg}$.
6. **Walk projection.** Every $\Pi$-arc moves one step along an arc of the underlying
   tree of $R$: chains forward, bundle arcs backward. Any $\Pi$-cycle projects to a
   closed walk crossing each $R$-arc equally often in each direction. (Useful
   bookkeeping for the case analysis.)

## Proof architecture for sufficiency (peeling), and its exact status

Induction over instances $(G,\gamma,\beta)$ with PR + no-dead + $\Pi_{bg}$ acyclic:

* **Base [proved].** No free edges ⟹ orientation forced ⟹ Yes $\iff\Pi_{bg}$ acyclic
  (Reformulation Theorem).
* **Step.** Pick a corridor visitor $w^*$ whose departure $\mathrm{Dep}(w^*)$ is
  **Dep-minimal** (no other visitor's Dep in $\mathrm{anc}_{\Pi_{bg}}(\mathrm{Dep}(w^*))$
  — such exist since $\Pi_{bg}$ is acyclic) **and safe** (its ancestor web strands no
  free-adjacent pair at one corridor cell: not both $A$'s without $T$'s, not both $T$'s).
  Fire $S=\mathrm{anc}(\mathrm{Dep}(w^*))$ in topological order; recurse on the residual.
* **P1 [proved].** $S$ never contains another visitor's Dep (ancestor ⟹ smaller in every
  topological order, contradicting minimality). Consequently every visitor with $A/T$ in
  $S$ is *leaderless* there, and $w^*$ has no crosser-leaders.
* **Properness of the prefix [proved modulo safety].** Forced pairs: their bundles are in
  $\Pi_{bg}$ and the firing is topological, so the pair stays on the legal side of its
  diagonal. Free pairs: a collision means both tokens at one corridor cell — exactly what
  *safety* excludes ($A$/$T$ mixtures at different cells are proper: different colours).
* **Safe pick exists when the instance is Yes [proved].** Take any legal schedule and let
  $w_1$ be the first visitor to fire its Dep. Dep-minimality: an ancestor Dep would
  precede it in the schedule. Safety: if a free pair had both $T$'s (or both $A$'s
  without $T$'s) among $\mathrm{anc}(\mathrm{Dep}(w_1))$, then at the schedule moment just
  before $\mathrm{Dep}(w_1)$ **no** Dep has fired, so both tokens would simultaneously
  occupy the same corridor cell in a *proper* schedule — contradiction.
* **REMAINING GAP (the exchange/reorientation lemma).** If the instance is Yes and $w'$
  is *any* safe Dep-minimal pick, the residual after peeling $w'$ is again Yes.
  Equivalent orientation form: given an acyclic $\Pi(\sigma^*)$, re-orienting all free
  edges of $w'$ to $w'$-leads keeps some acyclic completion. Without this, the algorithm
  is only proved correct if it could *guess* the schedule's first departer.

## The instructive handcrafted configuration (exp10)

$R_{test}$ (13 colours): entry road $e_3\to e_2\to e_1\to x$ with side-split $e_1\to s$;
entries $f_1,h_1\to x$; corridor $x\to y$; exits $y\to a_1\to a_2$, $y\to b_1\to b_2$.
Unique spine $(x,y)$. Tokens $w^*[e_3\to b_1]$, $d[e_2\to s]$, $u_1[e_1\to a_1]$,
$u_2[e_1\to b_1]$, $v_1[f_1\to a_2]$, $v_2[h_1\to b_2]$; $G$: $w^*d$, $du_1$, $du_2$,
$v_1u_1$, $v_2u_2$, $v_1v_2$(free).

Facts (machine-checked): $\Pi_{bg}$ acyclic, instance Yes; $T(v_1),T(v_2)\in
\mathrm{anc}(\mathrm{Dep}(w^*))$ while $\mathrm{Dep}(v_i)\notin$; $w^*$ is Dep-minimal but
**unsafe** — "complete $w^*$ first" is infeasible (both free partners would be parked at
$y$). Safe picks $v_1,v_2$ exist, and the min-heap Kahn rule found one under all 720
vertex orderings. This exhibits why the safety condition is necessary in the peeling rule
and why naive "τ-min Dep" is only accidentally correct.

## Conclusions

- Necessity of the three checks: **proved**. Sufficiency: overwhelming empirical support
  + a proof reduced to one exchange-type lemma (REORIENT) with all supporting structure
  proved.
- The class is **checkable in $O(k^2)$ on $\overrightarrow{R}$** (no colour with a merge
  strictly above and a split strictly below ⟺ short-spined; verify) and gives a
  linear-time-ish per-instance algorithm.

## Next steps

1. Implement the safe-pick peeling + the REORIENT check; stress both (randomized safe
   picks!) on all exhibits + custom families like $R_{test}$.
2. Prove REORIENT (attack: a $\Pi(\sigma')$-cycle through a re-oriented arc must re-enter
   $w'$'s web from outside; use P1 + safety + the road lemmas to force a $\Pi_{bg}$-cycle
   or an unusable orientation).
3. Multi-spine short-spined case: the corridor structure overlaps ((10,0)+(10,10) in
   others_3/4 — already covered by the verification); adapt the visit/peel definitions.
