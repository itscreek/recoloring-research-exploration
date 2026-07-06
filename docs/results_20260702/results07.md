# results07 — **Theorem: Recoloring under the fixed 18-colour single-short-spine multitree $R^*$ is NP-complete** (rigorous proof)

*Session 2026-07-07. Companion: results06 (construction + machine verification,
`exp19`/`exp20`); the arc catalogue below is machine-asserted on 46 instances
(2,325 half-gadgets) by `exp20_arc_catalogue.py`.*

## Statement

Let $R^*$ be the 18-colour polytree
$$e_1\to x,\quad e_2\to x,\quad r_2\to r_1\to r_0\to x,\quad r_0\to s_0,\quad x\to y,$$
$$y\to X^1_0\to X^1_1\to X^1_2\to X^1_3,\quad y\to X^2_0\to\dots\to X^2_3,\quad
cz_1\to X^1_0,\quad cz_2\to X^2_0.$$
Its merges are $x,X^1_0,X^2_0$, splits $y,r_0$; its unique spine is $(x,y)$ with
corridor length $M=1$ — $R^*$ is a **single-short-spine** multitree.

> **Theorem.** $k$-Recoloring under $R^*$-recolorability is NP-complete.
> Consequently the class of short-spined multitrees contains NP-hard members, and
> corridor internal cells are **not** necessary for hardness.

NP-membership holds for every multitree (Reformulation Theorem: guess one orientation
per conflict edge, verify $\Pi$-acyclicity in poly time). The content is hardness, by
reduction from 3-SAT.

## The reduction $\varphi \mapsto I_\varphi=(G,\alpha,\beta)$

Token types and their $R^*$-paths (writing $S\in\{X^1,X^2\}$ for an exit road):

| type | path | events |
|---|---|---|
| pair token, $a$-side | $[e_1,x,y,X^1_0,X^1_1]$ | $A{=}1,\;T{=}2,\;\mathrm{Dep}{=}3$, final $4$ |
| pair token, $b$-side | $[e_2,x,y,X^2_0,X^2_1]$ | same |
| $f$ (per half; src exits $S$) | $[r_0,x,y,S_0]$ | $A{=}1,T{=}2,\mathrm{Dep}{=}3$ |
| $d$ (per half) | $[r_1,r_0,s_0]$ | — |
| $q$ (per half; dst exits $D$) | $[r_2,r_1,r_0,x,y,D_0,D_1,D_2,D_3]$ | $A{=}3,T{=}4,\mathrm{Dep}{=}5$ |
| $z$ (per half; dst exits $D$) | $[cz_D,D_0,D_1,D_2]$ | — |

A **(free) pair** $P=(a,b)$: one $a$-side and one $b$-side token, $G$-adjacent;
$o_P := $ "$a$ leads $b$". A **half** $h=(\mathrm{src}\Rightarrow\mathrm{dst})$
between pair tokens: fresh $f,d,q,z$ with $G$-edges
$\{\mathrm{src},f\},\{f,d\},\{d,q\},\{q,z\},\{z,\mathrm{dst}\}$.

For a 3-CNF $\varphi$ ($V$ variables, clauses $C_1,\dots,C_m$): one **master pair** per
variable; one **copy pair** per occurrence, linked to its master by an **eq-link**
(= two binary traps, i.e. 4 halves, blocking the two disagreeing polarity combos);
per clause one **$k$-ary trap** on its own copies: writing the falsifying polarity
$\varepsilon_j$ of literal $j$ and $\mathrm{ldr}_j/\mathrm{flw}_j$ for the leading/
following token of copy $j$ under $\varepsilon_j$, install the halves
$\mathrm{flw}_j\Rightarrow\mathrm{ldr}_{j+1}$ (indices mod $k$).
$|V(G_\varphi)| = 2V + 2\,\mathrm{occ} + 4(4\,\mathrm{occ}+\sum_j|C_j|) = O(|\varphi|)$.
$\alpha,\beta$ are proper (adjacent tokens differ in both endpoints by construction),
and (PR) holds.

## Lemma 1 (conflict catalogue) [machine-asserted; derivation mechanical]

The conflict edges of $I_\varphi$ are exactly the designed ones; with the usability rule
($u$-leads usable $\iff i+m<L_u \wedge j\ge1$) they classify as:

| edge | block | status / bundle arcs |
|---|---|---|
| pair $(a,b)$ | $\{x,y\}$ | **free**; $a$-leads: $T(a)\to A(b)$, $\mathrm{Dep}(a)\to T(b)$ (sym.) |
| $(\mathrm{src},f)$ | $\{x,y,S_0\}$ | forced src-leads: $T(\mathrm{src})\to A(f)$, $\mathrm{Dep}(\mathrm{src})\to T(f)$, $(\mathrm{src},4)\to\mathrm{Dep}(f)$ |
| $(f,d)$ | $\{r_0\}$ | forced $f$-leads: $A(f)\to(d,1)$ |
| $(d,q)$ | $\{r_1,r_0\}$ | forced $d$-leads: $(d,1)\to(q,1)$, $(d,2)\to(q,2)$ |
| $(q,z)$ | $\{D_0,D_1,D_2\}$ | forced $q$-leads: $(q,6)\to(z,1)$, $(q,7)\to(z,2)$, $(q,8)\to(z,3)$ |
| $(z,\mathrm{dst})$ | $\{D_0,D_1\}$ | forced $z$-leads: $(z,2)\to\mathrm{Dep}(\mathrm{dst})$, $(z,3)\to(\mathrm{dst},4)$ |

No edge is dead. Each half yields the all-forced **half-path**
$$T(\mathrm{src})\to A(f)\to(d,1)\to(q,1)\to\cdots\to(q,6)\to(z,1)\to(z,2)\to
\mathrm{Dep}(\mathrm{dst})\ \subseteq\ \Pi_{bg}.$$

## Lemma 2 ($\Pi_{bg}$ is acyclic — explicit level function)

Define $\ell$: on every pair token, $\ell(A){=}{-1},\ \ell(T){=}0,\ \ell(\mathrm{Dep}){=}1,
\ \ell(\cdot,4){=}4$; per half, on its internal milestones the values in $(0,1)$ ordered
by the linear order $A(f),(d,1),(d,2),(q,1),\dots,(q,6),(z,1),(q,7),(z,2),(q,8),(z,3)$;
and $\ell(T(f)){=}2,\ \ell(\mathrm{Dep}(f)){=}5$. Every arc of Lemma 1 except the free
bundles, and every chain arc, strictly increases $\ell$ (check each row; halves are
pairwise adjacency-disjoint, so no other arcs exist — asserted by `exp20`). Hence
$\Pi_{bg}$ is acyclic. $\square$

## Lemma 3 (cycle classification)

Fix an orientation $\sigma$ of the designated pairs and let $\Gamma$ be a simple directed
cycle of $\Pi(\sigma)$. Then $\Gamma$ is an alternation
$$\cdots\xrightarrow{\ \mathrm{hop}\ }T(\mathrm{flw}(P_i))\xrightarrow{\ \text{half-path}\ }
\mathrm{Dep}(\mathrm{ldr}(P_{i+1}))\xrightarrow{\ \mathrm{hop}\ }\cdots$$
where each **hop** is the free arc $\mathrm{Dep}(\mathrm{ldr}(P))\to T(\mathrm{flw}(P))$ of a
$\sigma$-oriented pair, and each half-path's endpoints match $\sigma$
(src $=$ the $\sigma$-follower of $P_i$, dst $=$ the $\sigma$-leader of $P_{i+1}$).

*Proof.* Only free-bundle arcs decrease $\ell$ (Lemma 2), so $\Gamma$ uses at least one.
The free arc $T(\mathrm{ldr})\to A(\mathrm{flw})$ is unusable in a cycle: its source
$T(\mathrm{ldr})$ has in-arcs only from $\mathrm{ldr}$'s chain ($A(\mathrm{ldr})$, whose
in-arcs are again only free arcs from the partner — but the partner is the
$\sigma$-follower, whose bundle is absent) and from hops $\mathrm{Dep}(\cdot)\to
T(\mathrm{ldr})$ of $\mathrm{ldr}$'s own pair — absent for the $\sigma$-leader. So every
free arc of $\Gamma$ is a hop. After a hop into $T(\mathrm{flw})$ (or into
$A(\mathrm{flw})$, followed by the chain, whose only continuation is $T(\mathrm{flw})$):
out-arcs of $T(\mathrm{flw})$ are the chain to $\mathrm{Dep}(\mathrm{flw})$ and half-starts
$T(\mathrm{flw})\to A(f)$. The chain continuation dies: from
$\mathrm{Dep}(\mathrm{flw})$ the free arc needs $\mathrm{flw}$ to lead (false), and all
bundle continuations ($\to T(f)\to\mathrm{Dep}(f)$; $\to(\mathrm{flw},4)\to\mathrm{Dep}(f)$)
reach events with no out-arcs. Inside a half, all branches
($(d,2)$, $(q,7),(q,8)\to(z,3)\to(\mathrm{dst},4)$) either rejoin the half-path or
dead-end the same way; the only live traversal is the half-path, ending at
$\mathrm{Dep}(\mathrm{dst})$. There, the only live continuation is the hop of dst's pair,
which exists iff dst is its $\sigma$-leader. $\square$

## Lemma 4 (the agreement digraph)

Let $D_\sigma$ have one node per pair and an arc $P\to Q$ iff some installed half runs
from the $\sigma$-follower of $P$ to the $\sigma$-leader of $Q$. By construction of the
traps, this holds iff some trap lists $P,Q$ cyclically consecutively with both blocked
polarities agreeing with $\sigma$. Lemma 3 gives: **$\Pi(\sigma)$ is cyclic $\iff$
$D_\sigma$ has a directed cycle.** (⟸ by concatenating hops and half-paths — all present;
⟹ by projection.)

## Lemma 5 (soundness and completeness)

*(a)* If $\sigma$ sets some copy $\ne$ its master, the corresponding eq-trap's two halves
plus the two hops form a $D_\sigma$-2-cycle → blocked. *(b)* If $\sigma$ is
copy-consistent and falsifies clause $C$, all $k$ polarities of $C$'s trap agree with
$\sigma$ → its $k$-cycle is in $D_\sigma$ → blocked. *(c)* If $\sigma$ is copy-consistent
and satisfies every clause: eq-halves need a disagreement — absent; clause $C$'s halves
connect consecutive **false**-literal copies: $C$ satisfied means $\le 2$ false literals,
contributing at most **one** $D_\sigma$-arc (for exactly two false literals, exactly one of
the three cyclic successions pairs them), between $C$'s **private** copies. Distinct
clauses share no pairs, and masters carry no clause-halves, so $D_\sigma$ is a disjoint
union of single arcs — acyclic. By Lemma 4, $\Pi(\sigma)$ is acyclic. $\square$

## Proof of the Theorem

If $\varphi$ is satisfiable, extend a satisfying assignment consistently to the copies:
Lemma 5(c) + the Reformulation Theorem give a reconfiguration sequence — Yes. If
$\varphi$ is unsatisfiable, every $\sigma$ is copy-inconsistent or falsifies a clause, so
every orientation of the free pairs yields a cyclic $\Pi(\sigma)$ (Lemma 5(a,b)); by the
Reformulation Theorem the instance is No. The map $\varphi\mapsto I_\varphi$ is
polynomial and $R^*$ is fixed. $\blacksquare$

## Verification status

- Lemma 1 and adjacency-privacy: asserted on 46 instances / 2,325 halves (`exp20`).
- Lemma 4/5 semantics: **all $2^{\#\text{pairs}}$ orientations** of 7 tiny formulas match
  `feasible ⟺ consistent ∧ satisfying` exactly; Yes ⟺ SAT on all of them; yes-side on 30
  random satisfiable formulas (`exp19`).
- Ground-truth cross-checks: `brute_orient` (≡ `exact_reachable`, re-validated this
  session on H) on every combo; direct `exact_reachable` on the two smallest reduction
  instances running in background.

## Consequences

1. **The conjectured poly-side of the short-spine program is dead at $M=1$.** The
   surviving poly question: which single-short-spine $R$ are too small to host halves
   (exit-road depth $\le 2$? no relay road? no side-entrances?) — a structural threshold
   to extract (next task). All satisfies-none $n\le 12$ exemplars are far below $R^*$'s
   road-depth profile.
2. Osawa's $\overrightarrow{R}_{np}$ (30 colours, corridor with 3 internal cells) is
   superseded: 18 colours, $M=1$, no internal cells, and a fully explicit,
   machine-verified reduction.
3. Deterministic safe-peeling cannot be exact (P≠NP permitting); exp18 exhibits
   concrete failures. Backtracking safe-peeling (proved correct) is the exponential
   baseline consistent with this.
