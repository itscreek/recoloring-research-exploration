# Research Frontier — Recoloring under $\overrightarrow{R}$-recolorability (multitree) constraints

*This note is the working frontier handed to each new session. It states the problem, the
established (proved) facts, the open conjectures with their evidence, the most useful concrete
examples, reusable algorithms, and the ranked open questions. It is self-contained; for full
proofs see `docs/research_note.tex` (comprehensive, Japanese) and
`docs/report_research_session_1_5.md` (detailed prior-session report). Every claim below is
tagged **[proved]**, **[empirical]**, or **[conjecture]**.*

---

## 1. The problem

Let $C=\{0,1,\dots,k-1\}$ be a color set. A **recolorability digraph** $\overrightarrow{R}$
has vertex set $C$; an arc $(c,d)$ means color $c$ may be directly recolored to $d$.

**$k$-Recoloring under $\overrightarrow{R}$.**
*Given* a graph $G$ and two (proper) $k$-colorings $\alpha,\beta$ of $G$, *decide* whether
there is a sequence $\alpha=\gamma_0,\gamma_1,\dots,\gamma_\ell=\beta$ of proper $k$-colorings
in which each step recolors a single vertex $v$ along an arc
$(\gamma_{i-1}(v),\gamma_i(v))\in A(\overrightarrow{R})$.

**Focus.** We study $\overrightarrow{R}$ a **multitree**: a DAG in which there is at most one
directed path between any two vertices. **Main goal:** find as broad as possible a class of
multitrees $\overrightarrow{R}$ for which the problem is polynomial-time solvable, preferably
via a structural (or at least polynomially-checkable) condition on $\overrightarrow{R}$.

**Known landmarks (literature).**
- **[Osawa 2020]** NP-hard for a general **polytree** $\overrightarrow{R}$ (underlying tree);
  polynomial when $\overrightarrow{R}$ is an **arborescence**. A specific NP-complete
  $30$-vertex polytree $\overrightarrow{R}_{np}$ exists.
- **[Fuji et al. 2022]** Linear-time when $\overrightarrow{R}$ is a multitree satisfying
  condition **(S)** ("merges precede splits"; see §7).

The unpublished research note (`docs/research_note.tex`) adds a **greedy algorithm** plus three
sufficient conditions **(CP), (CV), (NCE)** on the path-relation graph that guarantee the
greedy algorithm is correct. Prior sessions greatly extended this. The rest of this document
is the current state of that program.

---

## 2. Core definitions (used throughout)

Let $\le_R$ be the reachability partial order of $\overrightarrow{R}$; for $a\le_R b$, $[a,b]$
is the vertex set of the unique $a\to b$ path.

**Necessary condition (PR) — Pointwise Reachability.** A Yes-instance requires
$\alpha(v)\le_R\beta(v)$ for every $v$.

**Auxiliary graph $\overrightarrow{G}_{\alpha,\beta}$.** On $V(G)$, with arc set
$A^1\cup A^2$ where
$A^1=\{(v,w):\{v,w\}\in E(G),\ \alpha(w)\in[\alpha(v),\beta(v)]\}$ and
$A^2=\{(v,w):\{v,w\}\in E(G),\ \beta(v)\in[\alpha(w),\beta(w)]\}$.
- **(NTC)** "no length-2 cycle" in $\overrightarrow{G}_{\alpha,\beta}$ — a **necessary**
  condition for Yes **[proved, Lemma 1]**.
- **(DAG)** $\overrightarrow{G}_{\alpha,\beta}$ acyclic — a **sufficient** condition for Yes
  **[proved, Lemma 2]**.

**Path Relation Graph $\mathscr{P}_{\overrightarrow{R}}$.** Vertices are intervals
$p=[s(p),t(p)]$ with $s(p)\le_R t(p)$. **Arc rule:**
$$(p,q)\in A(\mathscr{P})\iff s(q)\in p\ \lor\ t(p)\in q.$$
For $p=[a,b]$ with $a\ne b$, write $a^+=\operatorname{succ}(a)$ on $[a,b]$ and $p^+=[a^+,b]$.
A **clean** arc is $(p,q)\in A$ with $(q,p)\notin A$ (i.e. not part of a length-2 cycle); the
**clean-PRG** is $\mathscr{P}$ with all length-2-cycle arcs removed.

**Greedy algorithm (Algorithm 1).** Check (PR); build $\overrightarrow{G}_{\alpha,\beta}$;
if (NTC) fails output No, if (DAG) holds output Yes; else take a **sink SCC**, advance one
vertex $v$ (one step of its color toward $\beta(v)$) that keeps (NTC), and repeat. If no such
$v$ exists, output No. $\overrightarrow{R}$ is **greedy-decidable** if greedy is correct on
*every* instance under $\overrightarrow{R}$; greedy-decidable $\Rightarrow$ polynomial-time
solvable **[proved]**.

**The three sufficient conditions** (definitions in `problem.md` §Algorithm; each is a finite,
decidable property of $\overrightarrow{R}$ checkable via the FTMR oracle):
- **(CP)** — controls persistence of directed cycles under an advance.
- **(CV)** — no "stuck" configuration can arise while (NTC) holds.
- **(NCE)** — no emergence turns a Yes-coloring into a stuck one.
Each implies greedy-decidability **[proved, Theorems 2/4/6]**.

---

## 3. Established facts — the greedy class

### 3.1 Exact characterization of greedy-decidability [proved]

> **NSE theorem.** $\overrightarrow{R}$ is greedy-decidable $\iff$ it satisfies **(NSE)**
> ("No Stuck Emergence"): for every non-DAG Yes-coloring $\gamma$ and every admissible greedy
> move $\gamma\to\gamma'$, $\gamma'$ is again a Yes-coloring.

A coloring is **stuck** if $\overrightarrow{G}_{\gamma,\beta}$ has no length-2 cycle but is a
No-coloring (its sink SCC is a directed cycle on which every admissible move creates a
length-2 cycle — a *CV-bad cycle*). Proof via **Lemma A** (a non-DAG Yes-coloring always
admits an admissible greedy move) and the monotone potential
$\sum_v(|[\gamma(v),\beta(v)]|-1)$. (NSE) is finite/decidable, so it is the **broadest
possible greedy-based tractable class**.

> Each of (CP), (CV), (NCE) $\Rightarrow$ (NSE) **[proved]**. They forbid the single
> obstruction three different ways: (CV) forbids stuck colorings; (CP) forbids non-DAG
> Yes-colorings; (NCE) forbids the emergence that turns a Yes-coloring stuck.

### 3.2 The disjunction collapses: CV is redundant [proved, modulo one lemma]

> **CV-redundancy.**
> $\mathrm{CV}\iff\text{clean-PRG is a DAG}\ \Longrightarrow\ \mathrm{CP}\wedge\mathrm{NCE}$.
> Hence $(\mathrm{CP})\lor(\mathrm{CV})\lor(\mathrm{NCE})\iff(\mathrm{CP})\lor(\mathrm{NCE})$,
> and **satisfies-none $\iff\lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}$**.

The forward direction (clean-PRG a DAG $\Rightarrow$ all three) is immediate. The content is
the converse, which reduces to:

> **Stuck-Cycle Lemma (SCL)** *[**open**; exhaustively verified $n\le12$, sampled $n=13$].*
> If a clean cycle exists, a **stuck cycle** exists (a directed clean-PRG cycle in which every
> vertex is *blocked*: $(p_{i+1},p_i^+)\in A$ for all $i$).

Proved partial results toward SCL and CV-redundancy:
- **(CP)$\Rightarrow$SCL** **[proved]**; and $(\mathrm{CV})\wedge(\mathrm{CP})\Rightarrow
  \mathrm{NCE}$ **[proved]** (so the local type $(\mathrm{CP,CV,NCE})=(1,1,0)$ is impossible).
- **Blocking-subgraph characterization of ¬CV [proved].** Define $B$ on
  $V(\mathscr{P})$: arc $p\to q$ iff $p\to q$ is clean *and* $p$ is blocked by $q$ (for
  $p=[a,b]$: $a^+\in[s(q),t(q)]$). Then a stuck cycle exists $\iff B$ is not a DAG; stuck
  cycles are exactly the directed cycles of $B$. Gives an $O(|\mathscr{P}|^2)$ CV test with no
  cycle enumeration.
- **Cycle-instance dynamics [proved].** Realizing a clean cycle $C$ as a cycle-graph instance
  $I_C=(C_k,\alpha,\beta)$ with $\alpha(v_i)=s(p_i),\beta(v_i)=t(p_i)$: on $I_C$ admissible
  $\iff$ non-blocked. Every clean cycle either stays a clean cycle with strictly rising mean
  $\mu(C)=\frac1k\sum\operatorname{ord}(s(p_i))$ (case (a)) or its in-arc dies and the
  auxiliary graph becomes a DAG (case (b), greedy outputs Yes). Hence $\exists$ stuck cycle
  $\iff\exists$ a No-realizable clean cycle, and SCL $\iff$ every global-max-mean clean cycle
  is stuck.
- The max-mean potential alone is **provably insufficient** to close SCL (a case-(b) vertex
  exits to a DAG, yielding no contradiction against mean-maximality). A proof must exhibit a
  *different, higher-mean* cycle.
- **SCL $\Longleftarrow$ (R2) [proved reduction, generic case].** With
  **(R2):** *every case-(b) vertex $p_j$ of every clean cycle $C$ has
  $\operatorname{ord}(a_j^+)>\mu(C)$*, a global-max-mean clean cycle with only generic
  case-(b) vertices is stuck; modulo a finite edge case ($r=[a_j,a_j^+]\in C$),
  **(R2) $\Rightarrow$ SCL $\Rightarrow$ CV-redundancy** becomes a full theorem. (R2) verified
  $1362/1362$ ($n\le11$, min margin $0.833$) and on a $13056$-case $n=13$ sample. The
  LP/max-mean-duality route to (R2) is **proved dead** (it gives only the wrong-direction
  upper bound).

---

## 4. The reformulation — token sliding & edge orientation (the current backbone)

This greedy-free view is the most promising route to a class **strictly beyond** CP∨NCE.

> **Reformulation / Orientation Theorem [proved; brute-force = exact on $>13{,}400$ instances
> incl. large-$m$ and No-instances].** Multitree recoloring is **monotone token-sliding**:
> each vertex $v$ advances a token one step at a time along its unique path
> $P_v=(c_v^0,\dots,c_v^{L_v})$ from $\alpha(v)$ to $\beta(v)$. For an edge $\{u,v\}$ the shared
> colors form a single contiguous **diagonal** block. A monotone run stays strictly on one side
> of each diagonal, so each conflict edge picks one **orientation** ($u$-leads / $v$-leads), a
> bundle of precedence arcs on milestones; all position-0 milestones merge to a super-source
> `ZERO`. Then
> $$(G,\alpha,\beta)\text{ is Yes}\iff\exists\text{ an edge-orientation making the precedence
> digraph }\Pi\ \textbf{acyclic}.$$

This is **ORIENT-TO-ACYCLIC**: a *static*, greedy-free certificate. It is NP-hard for some
multitrees (else Osawa's $\overrightarrow{R}_{np}$ would be poly).

> **`aux` ≡ forcing dictionary [proved].** An $\operatorname{aux}(\alpha)$-arc $(v,w)$ $\iff$
> edge $\{v,w\}$ **forces** the $w$-leads orientation (the other side is infeasible). A
> **stuck cycle** is exactly an all-forced $\Pi$-cycle.

> **Decomposition Theorem + Isolation Lemma [proved; validated $9135/9135$].** Sink SCCs of
> $\operatorname{aux}(\gamma)$ solve in isolation and freeze to $\beta$:
> $\gamma$ Yes $\iff(\forall j:(G[S_j],\gamma|_{S_j},\beta|_{S_j})$ Yes$)\wedge\gamma^\dagger$
> Yes. Iterating reduces any instance to **core** instances (auxiliary graph = a single SCC).
> $\overrightarrow{R}$ is poly-solvable $\iff$ its cores are; greedy-decidability and
> NP-hardness both live entirely in cores.

> **ORIENT-FPT / exact core-solver [proved; 0 mismatch vs exact/brute incl. all known stuck
> cycles].** Let $H$ be the **conflict graph** (edges with non-empty shared color block). A
> conflict-degree-1 token, and more generally any **bridge** of $H$, lies on no $\Pi$-cycle;
> every $\Pi$-cycle lives in $H$'s 2-core. Fixing forced and bridge arcs and brute-forcing only
> the **free non-bridge** edges $\mathcal{F}$ decides recoloring **exactly for every
> multitree** in $O(2^{|\mathcal{F}|}\operatorname{poly}(n))$ — **polynomial when
> $|\mathcal{F}|=O(\log n)$**. Stuck cycles have $|\mathcal{F}|=0$ (all forced).

> **Forest Theorem [proved; $0/13{,}086$ vs exact].** If $H$ is a **forest**, the instance is
> Yes $\iff$ no conflict edge satisfies the **shadow-overtake** condition $(\star)$ (one
> endpoint's whole path is a contiguous interior sub-segment of the other's at a positive
> offset). Linear time, edge-local; every No certified by a single edge. (The naive "$H$ forest
> $\Rightarrow$ Yes" is **false** — formability of the bundle is required.)

> **Free ⟺ merge⇝split spine [proved; $0/7{,}198$].** A conflict edge is **free** (both
> orientations usable) $\iff$ its shared block is strictly interior to both paths $\iff$ the
> block's first color is a **merge** (indeg $\ge2$) and its last a **split** (outdeg $\ge2$) of
> $\overrightarrow{R}$. **Corollary:** if $\overrightarrow{R}$ has no merge⇝split spine then
> $\mathcal{F}=\varnothing$ for every $G$ and recoloring is poly — a clean, $G$-independent
> poly class from a finite check on $\overrightarrow{R}$.

---

## 4.5 The short-spine program — **REVERSED by session 2026-07-06/07**: single-short-spine is NP-hard; the poly conjecture re-scoped to saddles

*Sessions: 2026-07-02 built the program (`results01..04`, exp01–exp12); 2026-07-06/07
**refuted its central conjecture and proved NP-hardness** (`results05..08`, exp13–exp20,
`tools/peel.py`, `tools/roadgen.py`, `tools/gadgets.py`). Read §4.6 for the new state;
the material below it is kept for the machinery (which survives) with corrections
inline.*

### 4.6 Current state (2026-07-07)

> **Theorem [proved, results07; machine-verified end-to-end].** There is a FIXED
> 18-colour single-short-spine polytree $R^*$ (unique spine $(x,y)$, corridor length
> $M=1$, no internal cells) such that $k$-Recoloring under $R^*$ is **NP-complete**.
> Reduction from 3-SAT: variables = free pairs, occurrences = eq-linked private copy
> pairs, clauses = $k$-ary **traps** ($k$ half-gadgets in a cycle); the proof is by an
> explicit level function on $\Pi_{bg}$ + a cycle-classification lemma ("every
> $\Pi(\sigma)$-cycle is an alternation of pair-hops and half-paths", so infeasibility
> $\iff$ a cycle in the agreement digraph $D_\sigma$).

- **BG-completeness is FALSE** (results05): the 14-token **H configuration** satisfies
  PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic yet is No (`exact_reachable`-confirmed). L1 is false
  ($M{=}1$); "web-⊆-minimal picks are safe" is false; closure+2-SAT is **incomplete**
  (exp17-T4: No-instance where pairwise reasoning says Yes); **local confluence (C) is
  false** (exp18: deterministic safe-peeling returns wrong verdicts on reduction
  instances). Backtracking safe-peeling (proved, session 6) remains correct —
  exponential, as NP-hardness now demands.
- **The hardness mechanism** is exit-road queueing, not corridor parking: a **half**
  $T(\mathrm{src})\leadsto\mathrm{Dep}(\mathrm{dst})$ (4 tokens: same-exit front $f$,
  diverger $d$ at a depth-0 side split, deep crosser $q$, side-entrant $z$ at dst's
  first exit cell) is conditional-invisible to $\Pi_{bg}$ because $M\ge1$ separates the
  events $T$ and $\mathrm{Dep}$ inside each token.
- **The saddle case ($M=0$) falls too** (results09, `exp22`): the naive saddle halves
  self-block (results08), but the **diverger-routed redesign** (enter at
  $A(\mathrm{flw})$ via the pair's own hop; relay $g$/$m$ on the follower's entry road,
  skipping $\mathrm{Dep}(\mathrm{flw})$; entrant $z$ into dst) restores
  σ-conditionality: an **8-token saddle-H** refutes BG-completeness at $M=0$
  (`exact_reachable`-confirmed), 2-SAT is fooled at 78 tokens, and the whole reduction
  transplants to a fixed ≈19-colour saddle-spined $R^*_0$. **L2-saddle is false**
  (L1-saddle stays proved but never implied polynomiality). Results08's Saddle-BG
  conjecture was refuted the same day it was recorded.
- **The frontier is a road-profile hosting threshold**, not corridor length / spine
  count / internal cells: a unary saddle trap fits in ~11 colours, a saddle-H in ~15,
  the full reduction in ~19. **Hosting census (results10, exp23): of all 247
  satisfies-none exemplars ($n\le12$), 10 host a free pair, 2 host a single half
  (others_215/217 at $n=12$ — the most dangerous exemplars, stress them first), and
  NONE host an H** — exactly why every prior verification stayed clean.

> ~~Sub-threshold conjecture (results10)~~ and ~~escape-safety classification
> (results11/12, exp25)~~ — both superseded by the **H-synthesizer**
> (`exp27_h_synthesizer.py`, results13). Per free-pair shape the operative
> condition is **direct partner reachability** in the shape-event digraph
> $\Delta(R)$: $A(q)\leadsto\mathrm{Dep}(p)$ ∧ $A(p)\leadsto\mathrm{Dep}(q)$; the
> synthesizer samples randomized witness paths (avoiding chain-through routings and
> leaky c-crossing deliveries that close bg-cycles), instantiates tokens per
> same-shape run, and machine-verifies the resulting instance.
> **Verified BG-counterexamples on 66 of 142 single-spine $M\le1$ satisfies-none
> exemplars — including n11/others_5,6,7,8 (10 tokens each, exact-confirmed; the
> key mechanism: the saddle end-plug relay, an entry-side re-injection).** The
> first exemplar-level find was others_215 (8 tokens, `exp26`, results12).
> Remaining poly-candidate set: the **76 no-H exemplars** + multi-spine/$M\ge2$
> (105, unanalyzed). All found H's are unary-trap pairs — closure/unit-propagation
> still decides them; whether ternary traps (2-SAT killers) compose on H-carriers
> (NP-hardness inside $n\le12$) is the next hardness question, and the positive
> direction (no partner-path pair-shapes ⟹ BG-complete) is the poly-side theorem
> target. **Any poly conjecture must first survive exp27-style guided synthesis.**

### 4.5 (historical) The short-spine program as of session 2026-07-02

*Original text below; its conjecture 0 (BG-completeness) is now refuted — see above.*

**Corridor census [computational fact].** The corridor of a spine $(x,y)$ is the path
$x\to y$. All 9 satisfies-none $n=11$ polytrees have corridors with **no internal cells**
($M\le1$): others_1,2,5–8 a single saddle, others_9 a single $M=1$ spine, others_3/4 two
nested short spines. At $n=12$: 197/238 satisfies-none are short-spined (41 have
$M\ge2$, up to $M=5$). $\overrightarrow{R}_{np}$ has 3 spines; its main corridor
$c_\ell\to c_2\to c_1\to c_0\to c_r$ has **3 internal cells = the 3 colours of the
planar-3-colouring reduction** (internal cells act as parking spots). So spine *count* is
not the dichotomy parameter; internal corridor length is the hardness resource (but not
alone sufficient: (S)-multitrees may have long corridors and stay poly).

**Structure of single-short-spine instances [proved].** No merge strictly above $x$, no
split strictly below $y$; ancestors/descendants of the corridor form disjoint entry/exit
**roads**; usability restated: $u$-leads usable ⟺ $u$ continues past the block ∧ the
follower does not start at the block start; forced directions: same-entry → front leads,
same-exit → deeper leads, corridor plugs lead/follow accordingly; dead ⟺ forced
overtaking; free ⟺ both tokens fully cross with different entry *and* exit roads; every
live forced visitor pair carries corridor-cell arcs $D(\text{ldr})\to A(\text{flw})$
(interval precedences). Every $\Pi$-arc moves one step on und($R$): chains forward,
bundles backward (walk-projection bookkeeping).

> **BG-completeness [conjecture; >1.6M instances verified, 0 mismatches — incl.
> exhaustive $C_4$ (all $\alpha,\beta$) on others_1/3/5/9, sampled $C_5$/theta, and the
> dangerous side-entrance geometries].** For short-spined $\overrightarrow{R}$:
> $(G,\alpha,\beta)$ is Yes ⟺ (PR) ∧ no dead conflict edge ∧ $\Pi_{bg}$ := chains +
> forced bundles is acyclic. (Necessity of all three is **proved** for every multitree.)
> Would give a near-linear algorithm and a certified beyond-greedy class (all 9
> satisfies-none $n=11$ are ¬CP∧¬NCE and short-spined).

> **Peeling theorem [proved].** For every multitree with a unique spine of corridor
> length $\le1$, backtracking **safe-peeling** decides the problem correctly: peel a
> *safe* (web strands no free pair) *Dep-minimal* visitor by firing
> $\mathrm{anc}(\mathrm{Dep}(w'))$ topologically; base case = no free edges. Ingredients
> proved: P1 (webs contain no foreign Deps), P2 (prefix legality), P3 (a Yes-instance's
> schedule-first departer is a safe Dep-minimal pick), P4 (its residual stays Yes — via
> re-using the schedule's orientation; no exchange needed). Empirics: randomized-choice
> peeling correct on ~9,700 instances incl. the adversarial $R_{test}$.

> **BG-completeness ⟺ L1 ∧ L2** (static lemmas): **L1** a safe Dep-minimal pick always
> exists (under PR/no-dead/bg-acyclic + free edges); **L2** peeling preserves the three
> invariants. **L1 is proved for saddles** via the road-decomposition lemma S4 (webs live
> on one entry road; stranded pairs share a road, hence are never free). L1 fails to be
> trivial for $M=1$: `exp10`'s $R_{test}$ web strands a free pair — but the stranded
> tokens are themselves safe picks (conjecture: web-⊆-minimal picks are safe).

## 5. Open conjectures (with status)

0. ~~BG-completeness for short-spined $\overrightarrow{R}$~~ — **REFUTED 2026-07-06**
   (results05: the H configuration; the >1.6M verification was structurally too
   shallow). Moreover single-short-spine recoloring is **NP-hard for a fixed 18-colour
   $R^*$ [proved, results07]**, and L1, WEBMIN, closure+2-SAT-exactness, and local
   confluence (C) are all **false** at $M=1$. The surviving descendant is the
   **Saddle-BG conjecture** (§4.6): BG-completeness restricted to saddle-spined
   ($M=0$) multitrees, reduced to L2-saddle (L1-saddle proved). The backtracking
   safe-peeling procedure remains a proved correct (exponential) decision procedure
   for single-short-spine $\overrightarrow{R}$.
1. **Completeness Conjecture (CC)** *[conjecture; no counterexample to $n=13$].*
   $\lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}\Rightarrow\lnot(\mathrm{NSE})$, i.e.
   **greedy-decidable $\iff$ CP∨NCE**. Reduced to an **alignment lemma A1** (co-locating the
   ¬NCE emergence and the ¬CP Yes-detour on one outer cycle). No greedy-decidable
   satisfies-none multitree is known for $n\le13$ — the strongest evidence the greedy class is
   exactly CP∨NCE.
2. **(R2)** *[empirical; $1362/1362$ at $n\le11$]* — closing it makes CV-redundancy/SCL a full
   theorem (§3.2).
3. **Single-SCC conjectures C1 / C1′** *[verified $n\le13$, $1112/1112$].* A satisfies-none
   multitree has **exactly one** nontrivial clean-PRG SCC; with $\ge2$ such SCCs all are local
   type $(\mathrm{CP,CV,NCE})=(1,0,1)$ (parallel equal-size SCCs). Implies per-SCC disjunction
   $\equiv$ global disjunction (decomposing the PRG gives no broader class).
4. **Synthesis conjecture** *[conjecture, cheap to test].* The blocking-subgraph cycles (§3.2)
   $=$ the clean-restricted free-edge $\Pi$-cycles (§4). If true, it merges the SCL machinery
   with the cut-edge/forced-edge reductions.
5. **Sharpened dichotomy — REVISED 2026-07-07.** The old "spine capacity / parking"
   formulation is superseded (results06–08). Current working dichotomy:
   $\overrightarrow{R}\in\mathrm{P}$ for saddle-spined ($M=0$) multitrees
   (**Saddle-BG conjecture**, §4.6); NP-hard for $M\ge1$ multitrees hosting the
   half-gadget road profile (**theorem** for $R^*$); the non-hosting $M\ge1$ band
   (all satisfies-none $n\le12$) is open — the frontier is the hosting threshold.
6. **Witness-length bound B1** *[empirical].* Greedy-failure witnesses have outer-cycle length
   $L\le c\,|S|$ with $c\approx1.25$ ($L/|S|\in[0.82,1.2]$ across resolved $n=11,12,13$).

---

## 6. Concrete examples worth keeping

### 6.1 Canonical greedy-failure witnesses (¬NSE)
All confirmed witnesses are **one cycle plus one chord**: an outer Yes-cycle whose advance
emerges a chord arc that closes a strictly shorter **stuck** sub-cycle.
- **`others_9`** ($n=11$ satisfies-none). $G=C_9+\text{chord}(0,4)$.
  Explicit witness: $\alpha=[1,10,2,4,5,10,8,4,7]$, $\beta=[3,2,9,0,6,3,9,0,6]$;
  `exact`=Yes but greedy can output No. PRE-coloring $\gamma=(1,8,2,4,5,10,8,4,7)$ gives
  $\overrightarrow{G}_{\gamma,\beta}$ = the directed 9-cycle (chord inactive, Yes); advancing
  vertex $0$ ($1\to10$) activates chord arc $4\to0$, closing a length-5 stuck cycle (No).
- **`others_3`** ($n=11$): $G=C_{12}+\text{chord}(2,11)$.
  **`others_5`** ($n=11$): $G=C_{13}+\text{chord}(5,8)$.
- **`others_117`** ($n=13$): $G=C_{10}+\text{chord}(4,9)$,
  $\alpha=[10,9,0,1,4,3,10,9,0,5]$, $\beta=[7,12,1,2,8,6,7,12,2,6]$.

### 6.2 Realized stuck cycles (the ¬CV obstruction; where naive 2-SAT fails)
Realize a clean PRG cycle directly as $G=C_L$, $\alpha_i=s(p_i)$, $\beta_i=t(p_i)$: a
No-instance satisfying (NTC). Example (`others_9`, $L=5$): $\alpha=[7,10,8,2,4]$,
$\beta=[6,3,2,9,0]$ — `exact`=`brute`=`greedy`=No but **raw 2-SAT = Yes (false positive)**.
These are essential $\ge3$-edge $\Pi$-cycles made entirely of forced arcs. **Use these to test
any new algorithm** — random $\alpha,\beta$ almost never produce them.

### 6.2b $R_{test}$ — the unsafe-Dep-minimal-visitor configuration (2026-07-02, exp10)

12 colours: $e_3{\to}e_2{\to}e_1{\to}x$ with side-split $e_1{\to}s$; entries
$f_1,h_1{\to}x$; corridor $x{\to}y$ ($M=1$, unique spine); exits $y{\to}a_1{\to}a_2$,
$y{\to}b_1{\to}b_2$. Tokens $w^*[e_3,b_1]$, $d[e_2,s]$, $u_1[e_1,a_1]$, $u_2[e_1,b_1]$,
$v_1[f_1,a_2]$, $v_2[h_1,b_2]$; $G$-edges $w^*d,du_1,du_2,v_1u_1,v_2u_2$, and $v_1v_2$
free. Facts: $\Pi_{bg}$ acyclic, **Yes**, but $w^*$ is Dep-minimal with a web stranding
the free pair $\{v_1,v_2\}$ at $y$ — "complete $w^*$ first" is infeasible. **Test every
new peeling/ordering rule against this** (`experiments/exp10_handcrafted.py`).

### 6.2c The H configuration and the trap gadgets (2026-07-06/07)

**H** (results05, `experiments/exp14_h_config.py`): 14 tokens on a 25-colour
single-short-spine multitree; PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic yet **No**
(`exact_reachable`-confirmed). Every Dep-minimal visitor is an unsafe strander of the
unique free pair; each orientation closes a relay $\Pi$-cycle. **Regression: every
proposed characterization/algorithm must answer No on H.**

**$R^*$ and the gadget algebra** (results06/07, `tools/gadgets.py`,
`exp15/17/19/20`): the fixed 18-colour NP-hardness multitree; `Builder`/`SharedBuilder`
compose free pairs, halves, unary/binary/$k$-ary traps, eq/xor links. Key laws:
halves chain only through a pair's oriented hop (never $\mathrm{Dep}\to T$ inside a
token); blocked $\sigma$ ⟺ cycle in the agreement digraph $D_\sigma$; cross-clause
stitching killed by private eq-linked occurrence copies (eq-arcs fire only on
disagreement). The naive direct reduction (exp18) IS unsound — always use copies.

**$R^*_0$** (results08): the 17-colour saddle analogue — trap systems there are
$\Pi_{bg}$-cyclic (self-blocking), evidence for the Saddle-BG conjecture.

### 6.3 Spines that blow up parameters but stay easy
On `others_9` (spine $10\to8$), a bipartite family of free edges makes every edge free
($|\mathcal{F}|$ unbounded) yet the conflict graph is a single cycle — exact = Yes for all
sizes. Shows the orientation parameters (free-edge count, feedback) are individually unbounded
but the hard-looking extremes are easy; tractability must be parameterized by **spine
capacity/interaction**, not any single feedback number.

---

## 7. Structural conditions on $\overrightarrow{R}$ (this direction caps at the greedy class)

Merge $=$ indeg $>1$, split $=$ outdeg $>1$, saddle $=$ both.
- **(S)$\Rightarrow$CP, (M)$\Rightarrow$NCE [proved].** (S) "merges precede splits" (no saddle
  guard needed); (M) "splits precede merges" (requires the saddle guard). The greedy class
  CP∨NCE is far broader than (S)∨(M) (gap $52{,}643$ at $n\le11$).
- **(S)$\iff$Srev [proved]:** (S) is arc-reversal self-dual, so the NCE-side condition is
  genuinely (M), not the reversal of (S). CP is **not** a pure merge/split-ordering condition.
- **Restated CP [proved]:** CP $\iff$ at every clean-walk corner $(p_0,p_1,p_2)$,
  $(p_2,p_1^+)\in A$ or $(p_0,p_1^+)\in A$ (both arcs into the single advance $p_1^+$).
- **(S′)$\Rightarrow$CP [empirical; broader than (S) by $66{,}112$ at $n\le11$; proof reduces
  to Open 28.A].** (S′) = "no split⇝merge at distance $\ge2$".
- **CP is bracketed $(S')\subseteq\mathrm{CP}\subseteq(S'')$ [proved]**, where (S″) $=\lnot$(R2)
  with (R2) = "a distance-$\ge2$ split⇝merge with vertical room $\ge2$ on both sides" — the
  first explicit poly-checkable ¬CP certificate. $|\mathrm{CP}\setminus(S')|=29{,}012$,
  $|(S'')\setminus\mathrm{CP}|=2$ at $n\le11$ (so (S″) is necessary but not sufficient for CP).
- **The naive NCE mirror (M′)$\Rightarrow$NCE is FALSE** (FTMR-confirmed $n=10$
  counterexample): CP tolerates an adjacent split→merge, but **NCE tolerates no adjacent
  merge→split**. The sound combined structural class is **(S′)∨(M)**, not (S′)∨(M′). A genuine
  NCE broadening must be interval/branch-length-aware, not a distance relaxation.

---

## 8. Corrected / dead claims (do not repeat)

- **Raw 2-SAT relaxation of ORIENT-TO-ACYCLIC is NOT exact.** It gives false positives on the
  148 realized stuck cycles (§6.2). The correct algorithm adds a global acyclicity check of the
  forced sub-orientation (ORIENT-FPT). *Lesson: always validate against forced/structured
  No-instances, not random.*
- **The prior $\overrightarrow{R}_{np}$ reduction was unfaithful** — its $K_4$ instance is
  actually Yes. Any hardness reduction must be verified move-by-move with an explicit schedule.
- **"Forest $H$ $\Rightarrow$ Yes" is false** (1462 tree No-instances). Correct statement:
  Forest Theorem (§4).
- **Max-mean LP duality cannot prove (R2)/SCL** (wrong-direction bound only).
- **Per-SCC disjunction gives no broader class than the global disjunction** (via C1/C1′).
- **1-step cautious greedy is insufficient** for the $n=11$ cores (the trap is $\ge2$ steps
  deep).
- **(2026-07-02) No static event-order proves short-spine sufficiency.** Orienting free
  edges by arrival (or departure) topological order fails: the "Γ-lemma" and the "Arrival
  Lemma" ($A(z)\leadsto \mathrm{Dep}(w)\Rightarrow A(z)\leadsto A(w)$) are **false** —
  road-mediated arrival relations and exit-relays through side-entrances at the first exit
  cell break them. Sufficiency proofs must *peel* (dynamic prefix firing), not order
  statically.
- **(2026-07-02) "τ-min Dep peeling is safe" is not a theorem** — $R_{test}$ (§6.2b) has an
  unsafe Dep-minimal visitor; only the explicit safety check makes peeling sound (its
  all-orderings success in exp10 was a milestone-id artifact).
- **(2026-07-02) Spine count is not the dichotomy parameter** (others_3/4: 2 spines,
  empirically P; $\overrightarrow{R}_{np}$: 3 spines, NP-hard). ~~The hardness resource is
  corridor internal cells (parking spots)~~ — **REFUTED 2026-07-07**: $R^*$ is NP-hard
  with $M=1$ and no internal cells; the resource is exit-road queueing + the
  $T/\mathrm{Dep}$ event separation of $M\ge1$ (results06–08).
- **(2026-07-06) BG-completeness is FALSE for short-spined $\overrightarrow{R}$** (H,
  results05); massive random/exhaustive-small-graph verification was structurally too
  shallow — the counterexample needs a 14-token doubly-nested relay. *Lesson: verify
  conjectures against deliberately COMPOSED deep gadgets, not only random/exhaustive
  small instances.*
- **(2026-07-06) "Web-⊆-minimal Dep-minimal picks are safe" is FALSE** (8-token
  counterexample via core inflation by non-visitor exit-leaders, exp13-search).
- **(2026-07-07) Closure+2-SAT is NOT exact for single-short-spine** (exp17-T4: 8
  ternary traps; pairwise layer empty, truth No). Pairwise reasoning cannot decide
  these instances.
- **(2026-07-07) Local confluence (C) / deterministic safe-peeling is FALSE** (exp18:
  wrong verdicts on 9 reduction instances). Only backtracking safe-peeling is correct.
- **(2026-07-07) The naive 3-SAT reduction (clause traps directly on variable pairs)
  is unsound** — cross-clause "stitched" $D_\sigma$-cycles; the copies+eq-links fix is
  mandatory (exp18 vs exp19).

---

## 9. Reusable algorithms (faithful reconstructions)

Conventions: intervals $(s,t)$ are PRG vertices; `reach[a]` = colors reachable from `a`
(including `a`); `path(a,b)` = the unique $a\to b$ path. The full toolchain is in `tools/`
(`recolor.py`: `Recolorability`, `Instance`, `exact_reachable`, `build_Gab`, `greedy`,
`PathRelationGraph`; `prg_conditions.py`: `PRGAnalyzer`; `ftmr.py`: `check_edges`;
**`orient.py`** (2026-07-02, validated in `exp01`): `load_dot`, `spines`, `diagonal`,
`OrientInstance` (usability/bundles/$\Pi$/topo), `brute_orient` = ORIENT-TO-ACYCLIC).
Key session-2026-07-02 experiments: `exp03` closure/2SAT/TOPO candidates,
`exp06` bg-only solver, `exp07` exhaustive small-graph scans (per-pair cache),
`exp09/exp11` peeling (τ-min / randomized safe picks), `exp10` the $R_{test}$
handcrafted stress config. The 9 satisfies-none $n=11$ dot files are regenerated at
`data/n11_none/others/`, the 238 $n=12$ ones at `data/n12_none/others/` (labels match
prior sessions; verified via the others_9 witness).

Session 2026-07-06/07 additions: **`tools/peel.py`** (`PeelState`: corridor events
A/T/Dep, webs — which are in-closed! — Dep-minimality, safety, peel with properness
assertions, `peel_solve`, `peel_tree_verdicts` = the proved backtracking procedure);
**`tools/roadgen.py`** (road-geometry $R$ generator + role-typed instance/motif
samplers); **`tools/gadgets.py`** (`Builder`/`SharedBuilder`: free pairs, halves,
traps, eq-links; `combo_report` enumerates all orientation combos vs $\Pi$-acyclicity —
the per-instance complete verifier). Experiments: `exp13` lemma stress, `exp14` the H
regression, `exp15` gadget algebra, `exp16` (failed eq-chain H2 — instructive),
`exp17` k-ary traps + 2-SAT fooling, `exp18` naive reduction (unsound; confluence
counterexamples), `exp19` the corrected verified reduction, `exp20` the machine-checked
arc catalogue.

### PRG arc rule and clean arcs
```python
def in_interval(c, p, reach):
    """c in [s(p), t(p)]  <=>  s(p) <=_R c <=_R t(p)."""
    s, t = p
    return (c in reach[s]) and (t in reach[c])

def prg_arc(p, q, reach):
    """(p,q) in A  <=>  s(q) in p  or  t(p) in q."""
    return in_interval(q[0], p, reach) or in_interval(p[1], q, reach)

def is_clean(p, q, reach):
    """clean arc = (p,q) in A and (q,p) not in A (no length-2 cycle)."""
    return prg_arc(p, q, reach) and not prg_arc(q, p, reach)
```

### Blocking subgraph: enumeration-free CV test
```python
def successor_on_path(a, b, path):
    return path(a, b)[1]                      # a^+ = first step on a -> b

def blocking_subgraph(vertices, reach, path):
    """Arc p->q iff p->q clean and p blocked by q (a^+ in [s(q),t(q)])."""
    arcs = []
    for p in vertices:
        a, b = p
        if a == b:
            continue
        ap = successor_on_path(a, b, path)
        for q in vertices:
            if q != p and is_clean(p, q, reach) and in_interval(ap, q, reach):
                arcs.append((p, q))
    return arcs
# CV holds  <=>  blocking_subgraph is a DAG   (matches FTMR's CV on every n<=12)
```

### Diagonal conflict & usable-orientation test (reformulation)
```python
def diagonal(Pu, Pv):
    """Shared color block of token-paths Pu, Pv. Returns (i, j, m) or None."""
    setv = {c: q for q, c in enumerate(Pv)}
    common = sorted((p, setv[c]) for p, c in enumerate(Pu) if c in setv)
    if not common:
        return None
    i, j = common[0]
    return i, j, len(common) - 1              # contiguous, equal offset (multitree)

def orientation_status(Pu, Pv):
    d = diagonal(Pu, Pv)
    if d is None:
        return "no-conflict"
    i, j, m = d
    Lu, Lv = len(Pu) - 1, len(Pv) - 1
    u_leads = (i + m < Lu) and (j >= 1)       # usable: formable & ZERO-free
    v_leads = (j + m < Lv) and (i >= 1)
    if not u_leads and not v_leads:
        return "No"        # shadow-overtake (*): single-edge No-certificate
    if u_leads and v_leads:
        return "free"      # both usable  <=>  merge⇝split spine
    return "forced"        # exactly one usable
# Forest Theorem: H a forest => Yes  <=>  no conflict edge returns "No".
```

### Regression sanity check (reformulation/FPT beat greedy and raw 2-SAT)
The realized stuck cycle from `others_9`: on $G=C_5$, $\alpha=(7,10,8,2,4)$,
$\beta=(6,3,2,9,0)$ the truth is **No**; `exact_reachable`=No, a correct FPT/orientation solver
= No, but **raw 2-SAT = Yes (wrong)**. Any new solver must reproduce No here.

---

## 10. Open questions, ranked by leverage

0. **The post-hardness program (§4.6; final session-7 state = results13)** — ranked:
   (a) **Is closure+2-SAT exact below the ternary threshold?** All 66 verified
   exemplar H's are unary-trap pairs — unit propagation decides them. Determine
   whether ternary traps (the 2-SAT killers, needing 3 disjoint pairs + 3
   partner-path segments) compose on any H-carrier exemplar: if yes → NP-hardness
   inside the $n\le12$ family; if structurally impossible → conjecture and prove
   **"closure+2-SAT is exact for $R$ without ternary-trap capability"** — the new
   poly-class candidate covering the H-carriers.
   (b) **Prove the positive direction for the 76 no-H exemplars**: no partner-path
   pair-shape in $\Delta(R)$ ⟹ no conditional cycles ⟹ BG-complete (the catalogue
   lemma: every $\Pi(\sigma)$-cycle segment is a $\Delta$-path from hop-landing
   events — the general-instance analogue of results07's Lemma 3).
   (c) **Extend $\Delta$/the synthesizer to multi-spine and $M\ge2$** (the 105
   unanalyzed exemplars, incl. others_3/4): per-spine pairs/hops, cross-corridor
   segments.
   (d) **Publish-grade write-up** of the $R^*$ NP-completeness theorem (results07) +
   the formal saddle transplant ($R^*_0$, exp19-style batch) + minimal-$k$ versions.
   (e) Sharpen the synthesizer into a decision procedure for "does $R$ admit an H"
   (complete path/leak search instead of randomized sampling) — the candidate
   poly-checkable dichotomy condition.

1. **Prove (R2)** — the PRG-local inequality "$\operatorname{ord}(a_j^+)>\mu(C)$ at every
   case-(b) vertex". It $\Rightarrow$ SCL $\Rightarrow$ CV-redundancy as a full theorem. Hard: a
   genuine global averaging statement (max-mean duality is dead). Handles: the case-(b) start
   is a split, near-max; close the finite $r\in C$ edge case.
2. **Test the synthesis conjecture** (§5.4): blocking-subgraph cycles $=$ clean-restricted
   free-edge $\Pi$-cycles. Cheap, computational; if true it unifies §3.2 and §4.
3. ~~Prove "single-spine ⟹ P"~~ — **REFUTED as stated** (single-short-spine $R^*$ is
   NP-complete, results07). Superseded by §10.0(a)/(b): Saddle-BG (L2-saddle) and the
   hosting threshold for the small satisfies-none $\overrightarrow{R}$.
4. **Prove (S′)$\Rightarrow$CP (Open 28.A)** — equivalently a ¬CP $\Rightarrow$ (R2)-family
   certificate — via the orientation/diagonal lens. Yields the exact CP boundary.
5. **Find the true NCE broadening** — *not* a merge⇝split distance relaxation (proved false);
   an adjacency-rigid room/second-branch condition, using spine geometry.
6. **Prove CC** ($\lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}\Rightarrow\lnot\mathrm{NSE}$) via the
   alignment lemma A1, plus C1/C1′ and B1. A single greedy-decidable satisfies-none multitree
   would *refute* CC and itself be a broader tractable class — none found to $n=13$.
7. ~~Build a faithful $\overrightarrow{R}_{np}$ instance~~ — **superseded**: the $R^*$
   reduction (results07, exp19) is fully explicit and machine-verified end-to-end,
   with 18 colours and $M=1$; it replaces $\overrightarrow{R}_{np}$ as the hardness
   anchor.
8. **Make "bounded conflict-feedback $\Rightarrow$ poly" a theorem** — replace the
   $2^{|\mathcal{F}|}$ brute in the core-solver by a provably-exact contraction over free
   non-bridge edges (currently empirically complete, $0/{\sim}6900$).
9. **Characterize structurally when spine capacity is bounded** for a fixed $\overrightarrow{R}$
   over all $G$ (the conjectured P ↔ bounded-spine dichotomy).

---

## 11. References
- **[Osawa 2020]** *Coloring Reconfiguration Problems and Their Generalizations.*
- **[Fuji, Ito, et al. 2022]** *Algorithms for coloring reconfiguration under recolorability
  digraphs.*
- `docs/research_note.tex` — comprehensive review (Japanese): the greedy algorithm,
  $\mathscr{P}_{\overrightarrow{R}}$, conditions (PR/NTC/DAG/CP/CV/NCE), Theorems 1–6, Lemma 3,
  the change-of-path-relation lemmas, and the NP-complete $\overrightarrow{R}_{np}$.
- `docs/report_research_session_1_5.md` — detailed prior-session report (the source of §3–§10
  above, with per-result provenance).
- `docs/CLAUDE_FTMR_INTERFACE.md` — the FTMR CP/CV/NCE oracle interface.
