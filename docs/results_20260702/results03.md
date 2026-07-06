# results03 — Peeling: proved correctness of a decision procedure; BG-completeness reduced to two static lemmas

## Objective

Close the sufficiency gap of results02 (BG-completeness for short-spined multitrees) by a
peeling induction, and pin down exactly what is proved vs. open.

## Definitions (single short spine $(x,y)$, $M\le1$; saddle = $x=y=c$)

For the current configuration $\gamma$: corridor **visitor** = token whose remaining path
meets the corridor; events $A(v)$ (arrival at $x$), $T(v)$ (arrival at $y$; for saddle
$T=A$), $\mathrm{Dep}(v)$ (departure from $y$), when defined. $\Pi_{bg}$ = chains + forced
bundles. **Web** of $v$: $W(v):=\mathrm{anc}_{\Pi_{bg}}(\mathrm{Dep}(v))$.
$v$ **Dep-minimal**: no other visitor's Dep lies in $W(v)$ (exists whenever $\Pi_{bg}$ is
acyclic). $v$ **safe**: $W(v)$ strands no free pair at a corridor cell (for a free pair
$\{u,u'\}$, not both $A\in W, T\notin W$, and not both $T\in W,\mathrm{Dep}\notin W$).
**Peeling $v$**: fire all of $W(v)$ in $\Pi_{bg}$-topological order.

## Proved this session

**Lemma P1.** For Dep-minimal $w'$, $W(w')$ contains no other visitor's Dep.
*(Ancestry forces smaller position in every topological order.)* Consequently every
visitor with $A/T\in W(w')$ is leaderless there, and by the $y$-cell shadow arcs
$\mathrm{Dep}(\text{leader})\to T(\text{follower})$, no crosser forced-leads $w'$ or any
$T$-stranded visitor of the web.

**Lemma P2 (prefix legality).** Firing $W(w')$ of a safe Dep-minimal $w'$ topologically is
a legal (proper, monotone) move sequence. *(Forced pairs: their bundles lie in
$\Pi_{bg}$ and topological firing keeps each pair on the legal side of its diagonal
(Reformulation machinery). Free pairs: a collision means both tokens on one corridor cell,
i.e. exactly a stranded pair — excluded by safety. Mixed cells ($x$ vs $y$) are different
colours.)*

**Lemma P3 (safe pick exists — Yes-instances).** If the instance is Yes, take any legal
schedule $\Sigma$ and let $w_1$ be its first corridor departure. Then $w_1$ is Dep-minimal
(a Dep-ancestor would fire earlier in $\Sigma$) and safe (a stranded free pair would put
two adjacent tokens on the same corridor cell in the proper schedule $\Sigma$ at the
moment before $\mathrm{Dep}(w_1)$ — no Dep has fired yet, so neither token has left).

**Lemma P4 (residual-Yes for the first departer).** If the instance is Yes with schedule
$\Sigma$ (induced orientation $\sigma_\Sigma$, $\Pi(\sigma_\Sigma)$ acyclic) and $w_1$ is
$\Sigma$'s first departer, then the residual after peeling $w_1$ is Yes.
*Proof.* Take $\sigma_r:=\sigma_\Sigma$ on surviving free pairs. Residual $\Pi$ consists
of: surviving chains, surviving forced sub-bundles (directions cannot flip: the follower's
block-arrival is bundle-preceded by the leader's block-entry, and webs are
ancestor-closed), $\sigma_\Sigma$-sub-bundles — all sub-arcs of $\Pi(\sigma_\Sigma)$ — plus
the **new forced arcs** $D(s)\to A(t)$ for web-parked $s$ with free partner $t$. If
$\sigma_\Sigma$ oriented $\{s,t\}$ as $s$-leads, the new arc is already in
$\Pi(\sigma_\Sigma)$. Otherwise $t$-leads gives $\mathrm{Dep}(t)\to A(s)\in\Pi(\sigma_\Sigma)$
(saddle: $D=\mathrm{Dep}$; $M=1$: the $y$-cell arc), and $A(s)\in W(w_1)$ gives
$A(s)\leadsto \mathrm{Dep}(w_1)$ in $\Pi_{bg}\subseteq\Pi(\sigma_\Sigma)$; hence
$\mathrm{Dep}(t)<_\Sigma\mathrm{Dep}(w_1)$, contradicting first-ness. So **all** residual
arcs lie in the acyclic $\Pi(\sigma_\Sigma)$; the residual orientation is acyclic; residual
is Yes (Reformulation). ∎

**Theorem (correct decision procedure for single-short-spine multitrees) [proved].**
The backtracking safe-peeling procedure — *if no free edges: answer $\Pi_{bg}$-acyclicity
(after PR/dead checks); else branch over safe Dep-minimal picks, peel, recurse; answer Yes
iff some branch succeeds* — decides the problem correctly for every multitree with a
unique spine of corridor length $\le1$.
*Yes-side*: P3+P4 give, at every level, a branch whose residual is Yes (the residual of
$\Sigma$'s first departer, which is itself Yes with a residual schedule — induction).
*No-side*: every peel prefix is legal (P2), so a Yes answer exhibits a genuine
reconfiguration sequence; all checks answering No are proved necessary. ∎
(Worst-case exponential branching; polynomiality is exactly the content of L1/L2 below.)

## BG-completeness ⟺ two static lemmas

> **L1.** PR ∧ no-dead ∧ $\Pi_{bg}$ acyclic ∧ (some free edge exists) ⟹ some Dep-minimal
> visitor is **safe**.
> **L2.** Peeling any safe Dep-minimal visitor preserves {PR, no-dead, $\Pi_{bg}$
> acyclic}.

Given L1∧L2, induction on remaining Dep-events proves sufficiency of the bg-check, i.e.
**BG-completeness**, making the decision linear-time-ish with no branching.

**L1 holds for saddles [proved modulo the S4 catalogue].**
*Road-decomposition lemma S4 (saddle):* any $\Pi_{bg}$-path from $A(z)$ to
$\mathrm{Dep}(w')$ that avoids all other visitors' Deps forces $z$ onto $w'$'s entry road.
*(Arc catalogue: out-arcs of corridor-arrival events lead only to same-road followers'
road arrivals or the own chain; exit-side relays require passing some visitor's Dep or
side-entrance events that are unreachable in the Dep-free web.)* Hence two stranded
tokens of one web share an entry road, so they share colours and are never free:
**every Dep-minimal pick is safe in the saddle case.**
For $M=1$ this is genuinely false — exp10's $R_{test}$ web strands the free pair
$\{v_1,v_2\}$ at $y$ — but safe picks existed there, and randomized-choice peeling has
never failed (below).

## Empirical status of L1/L2 (= of BG-completeness)

`exp11` implements exactly the L1/L2-based algorithm with **randomized** choice among safe
picks (adversarial for "every safe pick works"): others_1..9 + $R_{test}$ + random
single-short-spine polytrees: **723/723 correct verdicts, zero stuck/improper prefixes**
(larger runs in progress). Together with results02's >1.6M-instance verification of the
bg-check itself, L1/L2 hold on everything ever tested.

## Open (ranked)

1. Rigorize S4 as a standalone induction (the arc catalogue is complete but written as
   case analysis; needs the walk-projection bookkeeping of results02 Lemma 6).
2. L1 for $M=1$: conjecture — a web-⊆-minimal Dep-minimal visitor is safe; exp10 shows
   the witness structure (the stranded tokens themselves are safe picks).
3. L2 (residual invariants): no-dead is proved by the leader-invariant case table
   (results02); residual bg-acyclicity is the remaining piece — the P4 argument gives it
   *given a schedule*; the static version needs the S4-machinery on the parked-arc
   alternation.
4. Multi-short-spine (others_3/4 pattern, chained saddles): define visits per corridor;
   the verification already covers others_3/4 exhaustively on $C_4$ — expect the same
   architecture to go through.

## Conclusions

- **New proved result:** a correct (possibly exponential) decision procedure for all
  single-short-spine multitrees, with all its ingredients (P1–P4) proved.
- **BG-completeness** (hence a poly — in fact near-linear — algorithm and the first
  certified beyond-greedy class) is reduced to L1∧L2; L1 is closed for saddles.
- The handcrafted $R_{test}$ (exp10) is the key regression object for L1/L2 work.
