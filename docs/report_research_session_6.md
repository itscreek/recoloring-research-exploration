# Graph Theory Research Report — Session 6 (2026-07-02)

*Subject: $k$-Recoloring under $\overrightarrow{R}$-recolorability multitree constraints.
Synthesized from `results/results01.md`–`results04.md` and experiments `exp01`–`exp12` of the
2026-07-02 session. Companion to `report_research_session_1_5.md` (sessions 1–5); the live
frontier summary is `research_note.md` (§4.5 carries this session's program).*

---

## 1. Research Overview

**Goal.** Produce the first **rigorously certified beyond-greedy** polynomial class of
recolorability multitrees — i.e., a poly-time decision procedure valid for some
$\overrightarrow{R}$ that are ¬CP∧¬NCE — as a step toward the conjectured P vs NP-hard
dichotomy.

**Direction chosen.** Open question 3 of the inherited frontier: "single-spine ⟹ P", via the
edge-orientation reformulation (sessions 4–6 backbone). The session sharpened it to the
**short-spine program**: multitrees whose spine corridors have **no internal cells**.

**Methods.** (i) Full re-implementation and validation of the orientation machinery
(`tools/orient.py`, this directory started with empty `experiments/`/`results/`);
(ii) exhaustive and adversarial verification (per-pair-cached enumeration of *all* instances
on small graphs; targeted dangerous geometries); (iii) *operationalizing proofs as
algorithms with assertions* — every assertion is a lemma, and assertion failures are
proof-gap witnesses (this produced the session's key counter-configuration $R_{test}$).

**Outcome in one line.** A **proved-correct decision procedure** (backtracking safe-peeling)
for every single-short-spine multitree; the clean **BG-completeness** characterization
(Yes ⟺ PR ∧ no dead edge ∧ $\Pi_{bg}$ acyclic) verified on >1.6M instances and **reduced to
two static lemmas** (L1 proved for saddles); plus the structural discovery that corridor
*internal cells* — not spine count — are the NP-hardness resource ($\overrightarrow{R}_{np}$'s
main corridor has exactly the 3 internal cells that encode planar 3-coloring).

---

## 2. Established Mathematical Facts

Throughout: spine $=$ pair $(x,y)$, $x$ merge, $y$ split, $x\le_R y$; its **corridor** is the
unique path $x\to y$, of length $M=\mathrm{dist}(x,y)$; **short** means $M\le1$ (saddle when
$x=y=c$). $\overrightarrow{R}$ is **short-spined** iff every spine is short ⟺ no colour has
both a merge strictly above and a split strictly below it ($O(k^2)$-checkable).

### 2.1 Infrastructure validation (the session's foundation)

- `tools/orient.py` re-implements token paths, diagonals (Lemma 22.2 asserted at runtime),
  usability, bundles, the milestone precedence digraph $\Pi$ (position-0 milestones dropped
  ≡ ZERO super-source), and `brute_orient` = ORIENT-TO-ACYCLIC.
- Validated (exp01): `brute_orient` ≡ `exact_reachable` on 1,020 random instances across 17
  recolorabilities; all **52 realized stuck cycles** (from the blocking subgraph) verdict No
  with the naive pairwise 2-SAT fooled on 52/52 (the documented regression, reproduced).
- The 9 satisfies-none $n=11$ polytrees regenerated via FTMR search (counts match Table 1);
  **vertex labels match prior sessions** (verified via the known `others_9` witness
  $G=C_9+\mathrm{chord}(0,4)$, $\alpha=[1,10,2,4,5,10,8,4,7]$, $\beta=[3,2,9,0,6,3,9,0,6]$,
  exact=Yes). Data: `data/n11_none/others/others_1..9.dot`; the 238 satisfies-none $n=12$
  at `data/n12_none/others/`.

### 2.2 Spine/corridor census and the parking observation [computational facts]

| $\overrightarrow{R}$ | spines | max corridor $M$ | internal cells | status |
|---|---|---|---|---|
| others_1,2,5,6,7,8 | 1 saddle $(10,10)$ | 0 | 0 | satisfies-none |
| others_9 | 1, $(10,8)$ | 1 | 0 | satisfies-none |
| others_3,4 | 2 nested, $(10,0),(10,10)$ | 1 | 0 | satisfies-none |
| $n=12$ satisfies-none | 1–4 | 0–5 | **197/238 short-spined**, 41 with $M\ge2$ | satisfies-none |
| $\overrightarrow{R}_{np}$ | 3: $(c_\ell,c_\ell),(c_\ell,c_r),(c_r,c_r)$ | 4 | **3** | NP-hard |

In the $\overrightarrow{R}_{np}$ reduction, all original vertices cross the main corridor
$c_\ell\to c_2\to c_1\to c_0\to c_r$ and the 3 internal cells are exactly the 3 colours of
planar 3-coloring ("parking spots"; adjacent tokens parked inside must occupy distinct
cells). **Spine count is not the dichotomy parameter** (others_3/4 have 2 and are
empirically P; $\overrightarrow{R}_{np}$ has 3); internal corridor length is the hardness
resource — but not alone sufficient ((S)-multitrees may contain arbitrarily long corridors
and are linear-time solvable, since CP kills the synchronization gadgetry).

### 2.3 Structure of single-short-spine instances [proved]

Let $(x,y)$ be the unique spine.

1. **Roads.** No merge strictly above $x$, no split strictly below $y$ (either would create a
   second spine); for $M=1$ also outdeg$(x)=1$, indeg$(y)=1$. Hence ancestors of $x$ form
   vertex-disjoint directed **entry roads** (one per in-neighbour; every strict ancestor has
   indeg ≤ 1), descendants of $y$ disjoint **exit roads** (outdeg ≤ 1). Entry roads may have
   side-splits (divergers), exit roads side-merges (side-entrances).
2. **Usability restated.** For a conflict pair $\{u,v\}$ with block $B=[s,t]$:
   $u$-leads usable ⟺ $t\ne\beta(u)$ ($u$ continues past the block) ∧ $s\ne\alpha(v)$
   (the follower does not start at the block start). Hence **dead ⟺ forced overtaking**
   (one token's remaining path trapped inside the other's).
3. **Forced-direction table.** Same entry road: the front token leads. Same exit road: the
   deeper token leads (the shallower parks after being passed). Corridor plugs: start-plug
   leads, end-plug follows; a token parking on someone's remaining path = dead edge.
4. **Free ⟺ different roads.** $\{u,v\}$ free ⟺ both fully cross the corridor using
   different entry **and** different exit roads; the block is then exactly the corridor.
   Visitors sharing a road always share colours, hence are never free. With $p$ entries and
   $q$ exits the free graph has no triangles when $p=q=2$.
5. **Corridor-cell arcs.** Every live forced pair of corridor visitors carries
   $D(\text{leader})\to A(\text{follower})$ (and for $M=1$ both the $x$-cell arc
   $T(\text{ldr})\to A(\text{flw})$ and the $y$-cell arc
   $\mathrm{Dep}(\text{ldr})\to T(\text{flw})$) — interval precedences inside $\Pi_{bg}$.
6. **Walk projection.** Every $\Pi$-arc moves one step along an arc of the underlying tree
   of $R$: chains forward, bundle arcs backward. A $\Pi$-cycle projects to a closed walk
   crossing each $R$-arc equally often in both directions (bookkeeping tool for the case
   analyses).

### 2.4 BG-completeness — the theorem candidate

> **[conjecture; >1.6M instances, 0 mismatches].** For short-spined $\overrightarrow{R}$:
> $(G,\alpha,\beta)$ is Yes ⟺ **(PR)** ∧ **no dead conflict edge** ∧
> **$\Pi_{bg}$ := chains + forced bundles is acyclic**.
> Necessity of all three holds for *every* multitree **[proved]** ($\Pi_{bg}\subseteq
> \Pi(\sigma)$ for every feasible $\sigma$). Sufficiency = "free-edge choices never add an
> unavoidable obstruction". Gives a near-linear algorithm; no closure, no 2-SAT.

Evidence (ground truth `brute_orient`): exhaustive **all**-instance scans $G=C_4$ on
others_1 (344,751), others_9 (373,530), others_5 (227,251), others_3 (269,001) and $P_3$ on
others_1 (42,519); sampled $C_5$/theta on the dangerous-geometry exhibits (~450k more);
typed-sampler sweeps on others_1..9, $R_{test}$, random short-spined polytrees. The
dangerous geometries (side-entrance at the first exit cell; side-split at the last entry
cell — present in others_3..8) are covered exhaustively. Essential ≥3-free-arc $\Pi$-cycles
*do* occur (H-triangles/H-cycles of free edges) but **never in a No-instance** (exp05).

### 2.5 Peeling — the proved decision procedure

Definitions (current configuration $\gamma$): corridor **visitor** = token whose remaining
path meets the corridor; events $A$ (arrival at $x$), $T$ (arrival at $y$; $=A$ for
saddles), $\mathrm{Dep}$ (departure from $y$). **Web** $W(v):=\mathrm{anc}_{\Pi_{bg}}
(\mathrm{Dep}(v))$. $v$ **Dep-minimal**: no other visitor's Dep in $W(v)$. $v$ **safe**:
$W(v)$ strands no free pair at one corridor cell (not both $A\in W$ with $T\notin W$; not
both $T\in W$ with $\mathrm{Dep}\notin W$). **Peeling $v$**: fire $W(v)$ in
$\Pi_{bg}$-topological order.

> **P1 [proved].** Webs of Dep-minimal visitors contain no foreign Deps (an ancestor Dep
> precedes in every topological order). Via the $y$-cell shadow arcs, no crosser
> forced-leads $w'$ or any $T$-stranded web member.
> **P2 [proved].** The peeling prefix of a *safe* Dep-minimal visitor is a legal move
> sequence (forced pairs: bundles ⊆ $\Pi_{bg}$, fired topologically, stay on the legal side
> of their diagonal; free pairs: a collision is exactly a stranded pair, excluded by
> safety; $x$-vs-$y$ mixtures are different colours).
> **P3 [proved].** In a Yes-instance, the schedule's **first corridor departer** is a safe
> Dep-minimal pick (a stranded free pair would put two adjacent tokens on one corridor cell
> inside the proper schedule, since no Dep has fired yet).
> **P4 [proved].** Peeling the first departer $w_1$ leaves a Yes residual. *Key trick — no
> exchange argument*: reuse the schedule's own orientation $\sigma_\Sigma$; every residual
> arc is an arc of the acyclic $\Pi(\sigma_\Sigma)$ **except** new parked-pair arcs
> $D(s)\to A(t)$; if $\sigma_\Sigma$ had oriented $\{s,t\}$ as $t$-leads, then
> $\mathrm{Dep}(t)\to A(s)\in\Pi(\sigma_\Sigma)$ and $A(s)\in W(w_1)$ give
> $\mathrm{Dep}(t)<_\Sigma\mathrm{Dep}(w_1)$ — contradicting first-ness. (Forced directions
> cannot flip after advancement: the follower's block-arrival is bundle-preceded by the
> leader's block-entry, and webs are ancestor-closed.)

> **Theorem [proved].** For every multitree with a unique spine of corridor length ≤ 1,
> **backtracking safe-peeling** (base case: no free edges ⟹ answer $\Pi_{bg}$-acyclicity;
> else branch over safe Dep-minimal picks) decides $k$-Recoloring correctly. Yes-side by
> P3+P4 (a good branch always exists); No-side because prefixes are legal (P2) and the
> base-case No-checks are necessary.

### 2.6 The reduction BG-completeness ⟺ L1 ∧ L2, and what is closed

> **L1**: PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic ∧ (free edges exist) ⟹ some Dep-minimal
> visitor is safe. **L2**: peeling a safe Dep-minimal visitor preserves
> {PR, no-dead, $\Pi_{bg}$-acyclic}. Given L1∧L2, induction on remaining Dep-events proves
> BG-completeness (no branching, near-linear).

- **L1 is proved for saddle spines**, via the **road-decomposition lemma S4**: any
  $\Pi_{bg}$-path $A(z)\leadsto\mathrm{Dep}(w')$ avoiding foreign Deps forces $z$ onto
  $w'$'s entry road (out-arcs of corridor-arrival events reach only same-road followers'
  road arrivals or the own chain; exit-side relays would need a foreign Dep or
  side-entrance events that are bg-unreachable). Two stranded tokens would share a road —
  never free. **Hence every Dep-minimal pick is safe in the saddle case.** (S4 is a complete
  arc catalogue; flagged for a final rigorous induction pass using the walk projection.)
- **L1 is genuinely nontrivial for $M=1$**: the $R_{test}$ web (§3.1) strands a free pair.
  Safe picks existed there (the stranded tokens themselves); conjecture: web-⊆-minimal
  Dep-minimal picks are safe.
- **L2**: residual no-dead is proved (leader-invariant case table); residual
  bg-acyclicity is the remaining piece (P4 gives it *given a schedule*; the static version
  needs the S4 machinery on the parked-arc alternation — partial analysis in results03
  shows the only visitor exit-leader of a parked token is $w'$ itself).
- **Confluence [empirical, exp12]:** exploring the **full** branch tree over all safe picks:
  336 instances, 2,136 branches, zero non-confluent, zero wrong. So every safe pick appears
  to work; local confluence (Newman) is an alternative route to polynomiality.

---

## 3. Interesting Concrete Examples

### 3.1 $R_{test}$ — the safety counter-configuration (exp10)

13 colours $\{e_3,e_2,e_1,s,f_1,h_1,x,y,a_1,a_2,b_1,b_2\}$, arcs
$e_3\to e_2\to e_1\to x$, $e_1\to s$ (side-split at the last entry cell), $f_1\to x$,
$h_1\to x$, $x\to y$, $y\to a_1\to a_2$, $y\to b_1\to b_2$. Unique spine $(x,y)$, $M=1$.
Tokens/G: $w^*[e_3\to b_1]$, $d[e_2\to s]$, $u_1[e_1\to a_1]$, $u_2[e_1\to b_1]$,
$v_1[f_1\to a_2]$, $v_2[h_1\to b_2]$; edges $w^*d, du_1, du_2, v_1u_1, v_2u_2$, and
$v_1v_2$ **free**.

Machine-checked facts: $\Pi_{bg}$ acyclic, instance **Yes**;
$T(v_1),T(v_2)\in W(w^*)$ while $\mathrm{Dep}(v_i)\notin W(w^*)$; $w^*$ is Dep-minimal but
**unsafe** — "complete $w^*$ first" is infeasible (both free partners would sit at $y$).
Mechanism: $v_i$ same-exit-leads $u_i$ (x-handoff into $u_i$'s corridor arrival), $u_i$'s
road-relays reach $w^*$ only through the side-diverger $d$ (full-crosser leaders are
excluded by the $y$-cell shadow + P1). *Uses*: regression object for L1/L2 work; shows the
safety condition is necessary and that naive τ-min peeling is only accidentally correct
(min-heap Kahn with per-token-contiguous milestone ids never picked $w^*$ in all 720 vertex
orderings — an implementation artifact, not a theorem).

### 3.2 Essential free-cycles are real but harmless (exp05)

Directed cycles of chosen free arcs (e.g. cyclic orientations of an H-4-cycle, or of
H-triangles when ≥3 entry/exit roads exist) are always $\Pi$-cycles with no violated unit
or pairwise constraint — "essential ≥3-free-arc obstructions". They occurred 40 times in
66 scanned resid≥3 instances, **always in Yes-instances** (transitive orientations exist).
So closure+2-SAT is incomplete *as a certificate language* but never wrong on short-spined
instances — consistent with BG-completeness making all of it unnecessary.

### 3.3 Verification landscape (what exhaustive means here)

The per-pair cache (`exp07`) enumerates **all** proper PR instances on a fixed small $G$:
every vertex gets an arbitrary $R$-path (52–53 paths at $k=11..13$), deduplicated by graph
automorphisms. $C_4$ = ~7.3M raw assignments → ~250–375k canonical instances per
$(R,G)$-pair, each decided by brute orientation. This is the strongest form of small-scale
evidence available and is what "exhaustive $C_4$" means in §2.4.

---

## 4. Counterexamples, Corrected Claims, Dead Routes (do not repeat)

- **No single static event-order proves sufficiency.** Orienting free edges by *arrival*
  topological order fails: the needed "Γ-lemma" ($A(z)\leadsto D(w)$ ⟹ orderable arrivals)
  is **false** — road-mediated relations force $A(v)\leadsto A(z)$ *and*
  $A(z)\leadsto D(v)$ simultaneously (legal: overlapping non-adjacent visits). Orienting by
  *departure* order fails symmetrically. The **Arrival Lemma** ("every path into
  $\mathrm{Dep}(w)$ yields one into $A(w)$") is **false**: exit-relays through
  side-entrances at the first exit cell hit $\mathrm{Dep}(w)$ with no shadow into $A(w)$.
  Consequence: sufficiency proofs must *peel* (dynamic), not order statically.
- **The first "Purity Lemma" (ρ ⊆ ▷*) is false as stated** — same mechanism; purity holds
  only web-locally (S4), which is exactly what the peeling argument uses.
- **"τ-min Dep peeling is safe" is not a theorem.** $R_{test}$ exhibits an unsafe
  Dep-minimal visitor; only the safety check makes the rule sound. All-orderings success in
  exp10 is an id-assignment artifact.
- **Spine count is not the P/NP-hard boundary parameter** (§2.2).
- 2-SAT/TOPO candidates (exp03/04): never wrong on 2,100 instances, but subsumed — under
  BG-completeness the closure itself is redundant (every closure-pass instance was Yes).

---

## 5. Reusable Code

Everything below is implemented and validated in this session's tree; snippets are
self-contained reconstructions in the project conventions.

### Spines, corridors, short-spinedness

```python
def merges(R):  return [c for c in range(R.k) if len(R.inn[c]) >= 2]
def splits(R):  return [c for c in range(R.k) if len(R.out[c]) >= 2]
def spines(R):  return [(x, y) for x in merges(R) for y in splits(R) if R.leq(x, y)]
def short_spined(R):
    return all(len(R.path(x, y)) - 1 <= 1 for (x, y) in spines(R))
```

### Usability (restated form) and the bg-check (the conjectured complete decider)

```python
# u-leads usable  <=>  block-end != beta(u)  and  block-start != alpha(v)
# (equivalently i+m < L_u and j >= 1 in diagonal coordinates)

def solve_bg_only(inst):
    """PR + no-dead-edge + acyclicity of chains+forced bundles.
    Conjecturally exact for short-spined R (>1.6M instances, 0 mismatches)."""
    oi = OrientInstance(inst)          # tools/orient.py
    if not oi.pr_ok:
        return False
    forced = {}
    for k, c in enumerate(oi.conflicts):
        a, b = oi.usable(c)
        if not a and not b:
            return False               # dead edge (shadow-overtake)
        if a != b:
            forced[k] = "u" if a else "v"
    return oi.pi_acyclic_partial(forced)
```

### Safe peeling (the proved procedure; deterministic version pending L1/L2/confluence)

```text
peel(gamma):
  classify conflicts; dead -> No; Pi_bg cyclic -> No; no free edge -> Yes
  visitors: tokens whose remaining path passes the corridor end y (Dep defined)
  webs:     W(v) = Pi_bg-ancestors of Dep(v)
  minimal:  v with no foreign Dep in W(v)
  safe:     W(v) strands no free pair (per corridor cell: not both A in/T out,
            not both T in/Dep out; saddle: not both A in/Dep out)
  if no safe pick -> No            # justified: P3
  pick any safe pick w' (empirically confluent; provably OK with backtracking)
  fire W(w') in topological order  # legal: P1+P2
  recurse
```

### $R_{test}$ (regression object — keep testing any new rule against it)

```python
e3,e2,e1,s,f1,h1,x,y,a1,a2,b1,b2 = range(12)
R_test = Recolorability(12, [(e3,e2),(e2,e1),(e1,x),(e1,s),(f1,x),(h1,x),
                             (x,y),(y,a1),(a1,a2),(y,b1),(b1,b2)])
tokens = {"w*":(e3,b1),"d":(e2,s),"u1":(e1,a1),"u2":(e1,b1),
          "v1":(f1,a2),"v2":(h1,b2)}
edges  = [("w*","d"),("d","u1"),("d","u2"),("v1","u1"),("v2","u2"),("v1","v2")]
# facts: Pi_bg acyclic; Yes; w* Dep-minimal but UNSAFE (web strands {v1,v2} at y)
```

*(Session file `experiments/exp10_handcrafted.py` used 13 colours with one unused id; the
12-colour form above is equivalent.)*

### Exhaustive small-graph scan pattern (exp07)

Per ordered pair of $R$-paths, precompute the conflict record (improper / none / dead /
forced+bundle / free+two bundles); enumerate all path-assignments to $V(G)$ canonically
under $\mathrm{Aut}(G)$; assemble $\Pi$ from cached records; compare candidate vs brute.
~1ms/instance in pure Python; $C_4$ exhaustive per $(R,G)$ in ~10–20 min.

---

## 6. Open Questions (ranked; = `research_note.md` §10.0)

1. **Rigorize S4** (road decomposition) as a standalone induction with the walk-projection
   bookkeeping — it closes L1-saddle definitively and is the engine for L2.
2. **L1 for $M=1$**: prove a safe Dep-minimal pick always exists (candidate: web-⊆-minimal
   picks are safe; the $R_{test}$ stranded tokens are the witness pattern).
3. **L2** (residual invariants) *or* **local confluence (C)**: if two safe Dep-minimal picks
   exist, peeling one preserves the other's safety/minimality (Newman + P4 ⟹ deterministic
   peeling correct ⟹ poly). Either route finishes single-short-spine BG-completeness.
4. **Multi-short-spine**: nested (others_3/4 — already exhaustively verified on $C_4$) and
   chained saddles; define per-corridor visits; expect the same architecture.
5. **The internal-cell frontier**: the 41 satisfies-none $n=12$ multitrees with $M\ge2$
   corridors — find where BG-completeness first breaks (type $(1,2)$: single spine, one
   internal cell, only 2 exemplars). This is the sharp edge of the parking dichotomy:
   internal cells enable mid-corridor parking, which is exactly what all short-spine proofs
   exclude.
6. **State the combined class**: CP∨NCE (greedy) ∪ short-spined is the current best
   poly-candidate landscape; check how much of the $n\le13$ satisfies-none world remains
   outside (41 at $n=12$; census $n=13$).
7. Everything from sessions 1–5 remains (R2/SCL, CC, $\overrightarrow{R}_{np}$ faithful
   instance, etc.) — see `research_note.md` §10.1–9.

---

## 7. Provenance

- Result files: `results/results01.md` (validation + census), `results02.md`
  (BG-completeness + evidence + structure lemmas), `results03.md` (peeling theorem,
  P1–P4, L1/L2 reduction, L1-saddle), `results04.md` (confluence).
- Experiments: `exp01` validation suite; `exp02` spine census (+ $\overrightarrow{R}_{np}$
  transcription); `exp03` closure/2SAT/TOPO candidates; `exp04` typed sampler;
  `exp05` essential-cycle scan; `exp06` bg-only solver; `exp07` exhaustive scans;
  `exp09` τ-min peeling; `exp10` $R_{test}$; `exp11` randomized safe peeling;
  `exp12` confluence.
- Tools: `tools/orient.py` (new; validated in exp01). Data: `data/n11_none/`,
  `data/n12_none/` (FTMR-regenerated, labels verified).
