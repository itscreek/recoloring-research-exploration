# Graph Theory Research Report — Session 1–5

*Subject: $k$-Recoloring under $\overrightarrow{R}$-recolorability multitree constraints. Synthesized from `results01`–`results31` (including the parallel Session‑6 directions A/B/C) against the research direction in `tmp/INSTRUCTIONS.md` and the problem statement in `problem.md`.*

---

## 1. Research Overview

**Goal.** Find a polynomial-time-solvable class of recolorability **multitrees** $\overrightarrow R$ (DAGs on the colour set $C=\{0,\dots,k-1\}$ with at most one directed path between any two vertices) for the coloring reconfiguration problem, as broad as possible and preferably structurally described. The baseline from the literature is Fuji et al.'s condition (S) ("merges precede splits" $\Rightarrow$ poly) and Osawa's NP-hardness for general polytrees; the unpublished research note adds a **greedy algorithm** and three sufficient conditions **(CP), (CV), (NCE)** on the path-relation graph $\mathscr P_{\overrightarrow R}$ that guarantee greedy-decidability.

**Scope and methods.** The explorations proceed in two coupled frameworks and three workstreams:

- **Greedy framework** (Sessions 1–3): characterize *exactly* when the note's greedy algorithm is correct, and locate the boundary of the disjunction (CP)∨(CV)∨(NCE).
- **Reformulation framework** (Sessions 4–6, the lead direction): attack the problem *directly* (greedy-free) via a static edge-orientation reformulation, a sink-SCC decomposition into "cores", and a feedback-parameterized exact solver.
- **Three parallel attacks** (Session 6): **(A)** PRG conditions / the greedy class; **(B)** recolorability-graph structure conditions (S),(M),(S′); **(C)** the reformulation / cores / ORIENT-FPT.

Methods are heavily computational: exhaustive enumeration of all multitrees up to $n\le 12$–$13$ via `nauty-gentreeg` + the independent **FTMR** C++ oracle (for CP/CV/NCE), an independent Python toolchain (`tools/recolor.py`, `PRGAnalyzer`), exact BFS reachability, and brute-force orientation solvers — with every algorithmic claim cross-checked against `exact_reachable` *including hard No-instances*.

**Divergence from the original goal.** The work expanded from "find a structural class" to a dual program: (i) *certify the exact greedy boundary* (proving the disjunction is exactly CP∨NCE and conjecturally complete), and (ii) *break past greedy* via the reformulation. The reformulation yields the genuinely-new tractable family (bounded conflict-feedback / bounded spine capacity), which is the clearest route to a class **strictly beyond** CP∨NCE; the pure-structure direction (B) was shown to cap at the greedy class.

---

## 2. Established Mathematical Facts

Throughout: $\overrightarrow R$ a multitree on colours $C$; $\le_R$ its (partial) reachability order; for $a\le_R b$, $[a,b]$ is the vertex set of the unique path $a\to b$. A PRG vertex is an interval $p=[s(p),t(p)]$; the **PRG arc rule** is
$$(p,q)\in A(\mathscr P_{\overrightarrow R})\iff s(q)\in p \ \lor\ t(p)\in q.$$
For $p=[a,b]$, $a\ne b$, $a'=\operatorname{succ}(a)$ on $[a,b]$ and $p^+=[a',b]$. "Clean" arc $=$ $(p,q)\in A,\ (q,p)\notin A$ (no length-2 cycle); **clean-PRG** $=$ $\mathscr P_{\overrightarrow R}$ with all length-2-cycle arcs removed.

### 2.1 Greedy-decidability: the exact characterization

> **Theorem (NSE characterization)** *[Theorem 1, results03; **proved**].* A multitree $\overrightarrow R$ is **greedy-decidable** $\iff$ it satisfies **(NSE)** ("No Stuck Emergence"): for every non-DAG **Yes**-colouring $\gamma$ and every admissible greedy move $\gamma\to\gamma'$, $\gamma'$ is again a Yes-colouring.

A colouring is **stuck** if its auxiliary graph $\overrightarrow G_{\gamma,\beta}$ has no length-2 cycle but is a No-colouring (its sink SCC is a directed cycle on which every admissible move would create a length-2 cycle — a *CV-bad cycle*). The proof uses **Lemma A** (a non-DAG Yes-colouring always admits an admissible greedy move; from the note's Lemma 3 that greedy is exact on cycle graphs) and the monotone potential $\sum_v(|[\gamma(v),\beta(v)]|-1)$.

> **Theorem** *[Theorem 2, results03; **proved**].* Each of (CP), (CV), (NCE) implies (NSE). They are three independent ways to forbid the single obstruction: **(CV)** forbids stuck colourings entirely, **(CP)** forbids non-DAG Yes-colourings entirely, **(NCE)** forbids the *emergence* turning a Yes-colouring into a stuck one.

Since (NSE) is a finite, decidable property of $\overrightarrow R$ (a bounded closed-walk configuration in $\mathscr P_{\overrightarrow R}$), greedy-decidable $\Rightarrow$ poly (note's Theorem 1), and (NSE) is the **broadest possible greedy-based tractable class**.

### 2.2 The disjunction collapses to CP∨NCE: CV-redundancy

> **Theorem (CV-redundancy)** *[results11; **proved for all CP-multitrees and the $(1,1,0)$ direction; the residual ¬CP⟹¬CV reduced to SCL, exhaustive $n\le 12$**].*
> $$\mathrm{CV}\iff \text{(Cycle)}\iff \text{clean-PRG is a DAG}\ \Longrightarrow\ \mathrm{CP}\wedge\mathrm{NCE}.$$
> Hence the greedy-tractable disjunction simplifies: $(\mathrm{CP})\lor(\mathrm{CV})\lor(\mathrm{NCE})\iff (\mathrm{CP})\lor(\mathrm{NCE})$, and **satisfies-none $\iff \lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}$**.

The forward implication "clean-PRG a DAG $\Rightarrow$ CP∧CV∧NCE" is immediate (the premises of CP/NCE quantify over clean closed *walks*, which a DAG lacks). The content is the converse direction $\lnot\mathrm{CV}\Rightarrow$ a stuck cycle; the note proved only (Cycle)$\Rightarrow$CV. The full theorem reduces to:

> **Stuck-Cycle Lemma (SCL)** *[**open**; exhaustively verified $n\le 12$ + $n=13$ sample].* If a clean cycle exists, a stuck cycle exists. (A **clean cycle** is a directed cycle of the clean-PRG; a **stuck cycle** additionally has every vertex *blocked*: $(p_{i+1},p_i^+)\in A$ for all $i$.)

Proven sub-results toward SCL:
- **(P3)** SCL holds whenever $\overrightarrow R$ satisfies (CP) *[results11; **proved**]* — via the greedy invariant "auxiliary graph stays a directed $k$-cycle", using note-lemmas L1/L2.
- **(P4)** $(\mathrm{CV})\wedge(\mathrm{CP})\Rightarrow(\mathrm{NCE})$ unconditionally *[results11; **proved**]* — so the pattern $(\mathrm{CP},\mathrm{CV},\mathrm{NCE})=(1,1,0)$ is impossible.
- **Cycle-instance dynamics** *[results15; **proved**]*: realize a clean cycle $C$ as the cycle-graph instance $I_C=(C_k,\alpha,\beta)$ with $\alpha(v_i)=s(p_i),\beta(v_i)=t(p_i)$; then on $I_C$, *admissible $\iff$ non-blocked* (Lemma 15.1). An admissible move is **case (a)** ($a_i^+\le t(p_{i-1})$: stays a clean $k$-cycle, mean $\mu(C)=\frac1k\sum_i\operatorname{ord}(s(p_i))$ strictly rises) or **case (b)** (in-arc dies, auxiliary becomes a DAG $\Rightarrow$ greedy outputs Yes) (Lemma 15.2). Hence (Theorem 15.3) **$\exists$ stuck cycle $\iff\exists$ a No-realizable clean cycle**, and (Cor 15.4) **SCL $\iff$ every global-max-mean clean cycle is stuck**.
- **(P5)** A global-max-mean clean cycle has no case-(a) vertex *[results11/15; **proved**]*.
- The max-mean potential is **intrinsically insufficient** to close SCL: a case-(b) vertex exits to a DAG (no cycle at all), so mean-maximality yields *no contradiction* against it. A proof must produce a different higher-mean cycle, not increase $\mu$ monotonically. *[results15, Cor 15.4; **proved limitation**].*

### 2.3 The blocking subgraph and the reduction SCL ⟸ R2 (Direction A)

> **Theorem 27.1 (blocking-subgraph characterization of ¬CV)** *[results27_dirA; **proved**].* Define the **blocking subgraph** $B$ on $V(\mathscr P_{\overrightarrow R})$ with arc $p\to q$ iff $p\to q$ is a clean arc *and* $(q,p^+)\in A$. Then a stuck cycle exists $\iff B$ contains a directed cycle, i.e. $\lnot\mathrm{CV}\iff B$ is not a DAG. The stuck cycles are *exactly* the directed cycles of $B$, giving an enumeration-free $O(|\mathscr P_{\overrightarrow R}|^2)$ CV test.
> *Blocked-simplification:* for a clean arc $p=[a,b]\to q$, $p$ is blocked by $q\iff a^+\in[s(q),t(q)]$.

> **Lemma 27.2 (case-(b) shape)** *[**proved**].* A case-(b) vertex $p_j=[a,b]$ with predecessor $p_{j-1}=[a',b']$ satisfies **either** $a=t(p_{j-1})=b'$, **or** $a'\le a<b'$ and $a$ is a **split** of $\overrightarrow R$. In both, $\operatorname{ord}(a)>\operatorname{ord}(a')$.

> **Lemma 27.3 (insertion construction)** *[**proved**].* For a case-(b) vertex $p_j$ with $b_j\ne a_j^+$ and $r:=[a_j,a_j^+]\notin C$, the sequence $D=(p_j^+,p_{j+1},\dots,p_{j-1},r)$ is a simple clean cycle through $p_j^+$ with $\mu(D)=\dfrac{k\,\mu(C)+\operatorname{ord}(a_j^+)}{k+1}$.

> **Theorem 27.4 (SCL ⟸ R2)** *[**proved reduction**, generic case]*, where
> **(R2):** every case-(b) vertex $p_j$ of every clean cycle $C$ has $\operatorname{ord}(a_j^+)>\mu(C)$.
> Under (R2), a global-max-mean clean cycle with only generic case-(b) vertices is stuck; hence (modulo a finite $r\in C$ edge case) **(R2) $\Rightarrow$ SCL $\Rightarrow$ CV-redundancy is a full theorem.**

(R2) is verified $1362/1362$ ($n\le 11$, min margin $0.833$) and $13056/13056$ ($n=13$ sample). The **LP/max-mean-duality route to R2 is proved dead** (max-mean potentials give only the *upper* bound $\operatorname{ord}(a_j^+)\le\mu^\*$; R2 is a genuine global averaging statement).

### 2.4 The Completeness Conjecture (CC)

> **Conjecture (CC)** *[**open**; no counterexample to $n=13$].*
> $$\lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}\ \Longrightarrow\ \lnot(\mathrm{NSE}),\quad\text{i.e.}\quad \text{greedy-decidable}\iff \mathrm{CP}\lor\mathrm{NCE}.$$

CC is exactly the statement that the note's disjunction is a *complete* characterization. Reduced (results06/10/12) to the **alignment lemma A1′**: in the (single, by C1) bad clean-SCC, the ¬NCE *emergence* and the ¬CP *Yes-detour* can be co-located on one outer cycle. The ¬(NSE) **witness template** (results05/06; **verified**) is: $G=C_L+$one chord; a colouring $\gamma$ with $\overrightarrow G_{\gamma,\beta}=C_L$ exactly (chord inactive, a non-DAG Yes-colouring); advancing one chord endpoint adds *exactly* the chord arc (an emergence with $(P(u),p_v)\in A,(P(u),p_v^-)\notin A$) which short-circuits $C_L$ into a strictly shorter **stuck** sub-cycle. Hence $\lnot(\mathrm{NSE}) = \lnot(\mathrm{NCE})\text{ emergence}\wedge(W\text{ Yes},\lnot\mathrm{CP})\wedge(B\text{ stuck},\lnot\mathrm{CV})$.

Supporting structural lemmas (results09; **proved**): in a stuck cycle $\operatorname{succ}(s(b_i))\in b_{i+1}$ for all $i$ (Lemma 1, "forward blocking is start-type"); every clean cycle has a "start-type entry" vertex $b_i$ with $t(b_{i-1})\notin b_i$ (Lemma 2). 

> **Conjecture (C1)** *[verified $n\le 13$, **1112/1112**].* A satisfies-none multitree has **exactly one** nontrivial SCC of the clean-PRG. Strengthened by **C1′**: with $\ge2$ nontrivial SCCs all are local type $(\mathrm{CP},\mathrm{CV},\mathrm{NCE})=(1,0,1)$ — two equal-size "parallel" SCCs (shared start/end sets, different matching, no cross-arcs). C1′ $\Rightarrow$ C1 $\Rightarrow$ the per-SCC disjunction (DISJ) is **equivalent to the global disjunction** (no broadening from decomposing the PRG).

Empirical CC frontier *[results28_dirA]*: of 131 $n=13$ satisfies-none small-SCC reps, **83 decided are all not greedy-decidable**, NOWITNESS$=0$; the only 2 unresolved are budget timeouts (both possess a stuck cycle, so a witness is expected). **No greedy-decidable satisfies-none multitree is known for $n\le 13$** — the strongest evidence that the greedy class is exactly CP∨NCE.

### 2.5 The edge-orientation reformulation (Direction C — the backbone)

> **Reformulation / Orientation Theorem 22.4** *[results21/22; **proved**, brute=exact $0/13{,}400+$ incl. large-$m$ and No-instances].* Multitree recoloring is **monotone token-sliding**: each vertex $v$ advances a token one step along its unique path $P_v=(c_v^0,\dots,c_v^{L_v})$ (Lemma 22.1). For an edge $\{u,v\}$ the shared colours form a single contiguous **diagonal** $D_{uv}=\{(i+s,j+s):0\le s\le m\}$ (Lemma 22.2). A monotone run stays strictly on one side of each diagonal, so each conflict edge picks one **orientation** ($u$-leads / $v$-leads), a bundle of precedence arcs on milestones $(x,p)$; all position-0 milestones merge to a super-source `ZERO`. Then
> $$(G,\alpha,\beta)\text{ is Yes}\iff \exists\text{ an edge-orientation making }\Pi=(\text{chains}+\textsf{ZERO})\cup(\text{chosen arcs})\textbf{ acyclic}.$$

This is **ORIENT-TO-ACYCLIC**: a *static* certificate, greedy-free, with transparent NP-membership. The orientation is NP-hard for some multitrees (else all multitree recoloring is poly, contradicting Osawa's NP-hard $\overrightarrow R_{np}$).

> **`aux`≡forcing dictionary** *[results23/24; **proved**].* An $\operatorname{aux}(\alpha)$-arc $(v,w)$ $\iff$ edge $\{v,w\}$ **forces** $w$-leads (the other side is infeasible: conflict at $w$'s start or $v$'s end). A **stuck cycle** is exactly an all-forced $\Pi$-cycle (`aux` a directed $L$-cycle).

> **Decomposition Theorem 16.2 + Isolation Lemma 16.1** *[results16; **proved**, validated 9135/9135].* Sink SCCs of $\operatorname{aux}(\gamma)$ solve in isolation and freeze to $\beta$:
> $$\gamma\text{ Yes}\iff\big(\forall j:\ (G[S_j],\gamma|_{S_j},\beta|_{S_j})\text{ Yes}\big)\wedge\gamma^\dagger\text{ Yes}.$$
> Iterating reduces *any* instance, in polynomially many freezes, to **core** instances (auxiliary graph = a single SCC). $\overrightarrow R$ is poly-solvable $\iff$ its cores are; greedy-decidability and NP-hardness both live entirely in cores.

### 2.6 ORIENT-FPT and the exact core-solver (Direction C)

> **Lemma 25.1 / 28.3 (locality, cut-edge)** *[**proved**].* Let $H$ be the **conflict graph** (subgraph of $G$ on edges with a non-empty shared colour). A conflict-degree-1 token lies on no $\Pi$-cycle; more generally any **bridge** of $H$ lies on no $\Pi$-cycle. Every $\Pi$-cycle projects to a closed directed walk in the token-orientation of $H$, hence lives in $H$'s 2-core.

> **Reductions 28.1–28.2** *[**proved**].* A both-unusable conflict edge $\Rightarrow$ **No**; a 1-usable (forced) edge's orientation is fixed in every acyclic $\Pi$.

> **Proposition 28.4 (`orient_fpt_v2`, exact core-solver)** *[**proved**, $0$ mismatch vs exact/brute incl. all 148 stuck cycles].* Fix the forced and bridge arcs as background; brute only the **free non-bridge** edges $\mathcal F$ and verify acyclicity. This decides recoloring **exactly for every multitree** in $O(2^{|\mathcal F|}\operatorname{poly}(n))$ — **polynomial when $|\mathcal F|=O(\log n)$**. Stuck cycles (all edges forced) have $|\mathcal F|=0$ and are decided with no search.

> **Forest Theorem 27.3** *[results27_dirC; **proved**, $0/13{,}086$ vs exact].* If $H$ is a **forest**, the instance is Yes $\iff$ no conflict edge satisfies the **shadow-overtake** condition $(\star)$ (one endpoint's whole path is a contiguous interior sub-segment of the other's at a positive offset). Linear time, edge-local; every No is certified by a *single* edge. This closes ORIENT-FPT's $f=0$ base case and proves all $\ge3$-token (global) obstructions live strictly inside $H$'s 2-core. (The naive "$H$ forest $\Rightarrow$ Yes" is **false**.)

> **Lemma 29.1 (free ⟺ merge⇝split spine)** *[results29_dirC; **proved**, $0/7{,}198$].* A conflict edge is **free** (both orientations usable) $\iff$ its shared diagonal block is strictly interior to both paths $\iff$ the block's first colour is a **merge** (indeg $\ge2$) and its last colour a **split** (outdeg $\ge2$) of $\overrightarrow R$. **Corollary 29.2:** if $\overrightarrow R$ has no merge⇝split spine then $fr=0$ for all $G$ and recoloring is poly — a clean, $G$-independent poly class from a finite check on $\overrightarrow R$.

> **Sharpened dichotomy conjecture** *[results29_dirC; **conjecture**].* $\overrightarrow R\in$ P $\iff$ its merge⇝split **spine capacity** is bounded (no instance forces an essential $\ge3$-edge bad cycle among free edges). Every small satisfies-none $\overrightarrow R$ ($n\le 12$) has $\le 4$ spines and is **empirically in P, beyond CP∨NCE** (`orient_fpt`=exact on $>30{,}000$ instances incl. the entire stuck-cycle family; no hard instance ever found). $\overrightarrow R_{np}$ ($n=30$) is NP-hard via *unbounded* spine capacity.

### 2.7 Structure conditions on $\overrightarrow R$ (Direction B — caps at greedy)

Merge $=$ indeg $>1$, split $=$ outdeg $>1$, saddle $=$ both.

> **(S)$\Rightarrow$CP, (M)$\Rightarrow$NCE** *[results19; **proved** ($S\iff$Srev), 0 exceptions $n\le 11$].* (S) "merges precede splits" needs **no** saddle guard; (M) "splits precede merges" **requires** the saddle guard (a merge-split saddle creates an emergence killing NCE). The greedy class CP∨NCE is far broader than the structural class (S)∨(M): gap $52{,}643$ at $n\le 11$.

> **(S)$\iff$Srev (reversal self-duality)** *[results14; **proved**].* The arc-reversal of (S) is again (S); so the NCE-side condition is genuinely $(M)$, not the reversal of (S). CP is **not** a pure merge/split-ordering condition ($\mathrm{CP}\setminus(S)=95{,}124$): the exact boundary needs interval/branch-length information.

> **(S′)$\Rightarrow$CP** *[results20; **empirical** 0 exceptions $n\le 11$, broader than (S) by $66{,}112$; proof reduced to Open 28.A].* (S′) $=$ "no split⇝merge at distance $\ge2$" (adjacent split→merge allowed).

> **Restated CP (Prop 27.1)** *[results27_dirB; **proved**].* $R$ satisfies CP $\iff$ at every clean-walk corner $(p_0,p_1,p_2)$, $(p_2,p_1^+)\in A$ **or** $(p_0,p_1^+)\in A$ (symmetric, arcs-only; both disjuncts are arcs into the single advance $p_1^+$). Validated $0$ mismatch / $310{,}854$ multitrees $n\le 11$.

> **Every ¬CP corner spans distance $\ge2$ (Lemma 28.2)** *[results28_dirB; **proved**].* The proved core of the (S′) intuition: an adjacent split→merge advances to the trivial interval $[\text{merge},\text{merge}]$ and *cannot* be the middle of a ¬CP corner.

> **(R2)$\Rightarrow$¬CP, hence CP$\Rightarrow$(S″) (Prop 30.1)** *[results30_dirB; **proved by construction**, 450/450].* (R2) $=$ "a distance-$\ge2$ split⇝merge $(x,y)$ with room $L_{\mathrm{in}}(x)\ge2$ and $L_{\mathrm{out}}(y)\ge2$"; (S″) $:=\lnot$(R2). This is the **first explicit poly-checkable ¬CP certificate**. Result: CP is **bracketed** $(S')\subseteq\mathrm{CP}\subseteq(S'')$, with $|\mathrm{CP}\setminus(S')|=29{,}012$ and $|(S'')\setminus\mathrm{CP}|=\mathbf{2}$ at $n\le 11$.

> **(WM)$\iff$(S) (Theorem 27.2)** *[results27_dirB; (S)$\Rightarrow$WM **proved**, $\Leftarrow$ exhaustive $n\le 11$].* The "walk-monotone" lemma (every clean walk has $s(p_0)\le t(p_\ell)$) — the engine of the note's $(S)\Rightarrow$CP — characterizes (S) exactly, so it **provably cannot reach (S′)** (false on $66{,}112$ multitrees). Any proof of (S′)$\Rightarrow$CP must use the advance $p_1^+$, not walk-monotonicity.

### 2.8 Cross-direction connections (synthesis payoff, results31)

- **The reformulation (C) is the common proof engine** that both (A) and (B) now reach for: B's Open 28.A nominates the orientation/diagonal lens; A's blocking subgraph $B$ and C's free⟺spine are the same geometry seen from two ends (a stuck obstruction = a directed cycle no orientation can break; the only orientation freedom sits on merge⇝split spines). **Synthesis conjecture:** A's blocking-subgraph cycles $=$ C's clean-restricted free-edge $\Pi$-cycles.
- **"split⇝merge" (B) and "merge⇝split spine" (C) are dual obstructions.** This explains B's NCE asymmetry: an adjacent merge→split is a length-0 spine NCE cannot absorb — a *structural reason* for the (M′) negative result (§4).
- **Two routes to "greedy class = CP∨NCE, and a class beyond it":** A closes the greedy boundary from inside (CC + SCL⟸R2); C builds the beyond-greedy class from outside (bounded spine $\Rightarrow$ P). The seam is the question "is spine-free $\subseteq$ greedy class, is bounded-spine strictly beyond?".

---

## 3. Interesting Concrete Examples

### 3.1 The canonical greedy-failure witnesses (¬NSE)

All confirmed witnesses are **a single cycle plus one chord** with identical mechanism (an outer Yes-cycle whose advance emerges a chord arc closing a stuck sub-cycle):

- **`others_9`** ($n=11$ satisfies-none, the note's figure up to relabelling). $G=C_9+\text{chord}(0,4)$; witness SCC size 9, a pure core. Fatal advance: vertex $0$, colour $1\to 10$.
  - PRE $\gamma=(1,8,2,4,5,10,8,4,7)$: $\overrightarrow G_{\gamma,\beta}$ is exactly the directed 9-cycle (chord inactive), non-DAG, **Yes**.
  - POST $\gamma'=(10,8,2,4,5,10,8,4,7)$: colour $10\in[\gamma(4),\beta(4)]$ activates chord arc $4\to 0$, closing the length-5 **stuck** cycle $0\!\to\!1\!\to\!2\!\to\!3\!\to\!4\!\to\!0$; **No**. (`exp01/exp11`.)
  - Explicit witness instance: $\alpha=[1,10,2,4,5,10,8,4,7]$, $\beta=[3,2,9,0,6,3,9,0,6]$, $G=C_9+\text{chord}(0,4)$; `exact`=Yes but `greedy_outcomes`$\supseteq\{$No$\}$.
- **`others_3`** ($n=11$): $G=C_{12}+\text{chord}(2,11)$; $|S|=10$, witness length $L=12$. Fatal advance vertex $11$, colour $2\to 10$, activating chord arc $2\to 11$, closing a stuck 4-cycle.
- **`others_5`** ($n=11$): $G=C_{13}+\text{chord}(5,8)$, $L=13$.
- **`others_117`** ($n=13$): $G=C_{10}+\text{chord}(4,9)$, $\alpha=[10,9,0,1,4,3,10,9,0,5]$, $\beta=[7,12,1,2,8,6,7,12,2,6]$.

*Why interesting.* They are minimal instances proving (CP)∨(CV)∨(NCE) is **necessary** for greedy-decidability at these multitrees, and they show the witness "cycle length" $L=|W|$ (the outer cycle), **not** $|B|$ (the stuck sub-cycle); empirically $L/|S|\in[0.82,1.2]$ across all resolved $n=11,12,13$ cases (toward a bound B1, $c\approx1.25$).

### 3.2 Realized stuck cycles (the ¬CV obstruction where 2-SAT fails)

Directly realizing a clean PRG cycle as $G=C_L$, $\alpha_i=s(p_i),\beta_i=t(p_i)$ produces **No-instances with NTC** ("stuck cycles"). Example (`others_9`, $L=5$): $\alpha=[7,10,8,2,4]$, $\beta=[6,3,2,9,0]$ — `exact`=`brute`=`greedy`=No but raw 2-SAT=Yes (§4). 148 such across `others_6,7,8,9`. They are *essential $\ge3$-edge cycles made entirely of forced arcs*.

### 3.3 Spine constructions that blow up parameters but stay easy

On `others_9` (spine $10\to8$, entries $\{1,5\}$, exits $\{2,3\}$), the bipartite cycle with token-paths $A_i:1\!\to\!10\!\to\!8\!\to\!2$ and $B_i:5\!\to\!10\!\to\!8\!\to\!3$ makes **every edge free** ($fr=2t$ unbounded) yet the conflict graph is a single cycle ($f=1$); exact = Yes for all $t$. Likewise a $K_{a,b}$ of free edges on one spine has $f_{\mathrm{free}}=(a-1)(b-1)$ unbounded but is trivially Yes by "advance all $A$, then all $B$". *Why interesting:* they show the three orientation parameters ($f$, $fr$, $f_{\mathrm{free}}$) are individually unbounded but **complementary** — the hard-looking extremes are all easy, so tractability must be parameterized by **spine capacity / interaction**, not any single feedback number.

### 3.4 Minimal structural boundary examples

- **Smallest ¬CP** ($n=9$, pattern $(0,0,1)$): clean cycle $[6,8]\to[5,1]\to[4,2]\to[7,3]$, using a split($5$)⇝merge($1$) at distance 2 with vertical room 2 on both sides — the seed of (R2).
- **Smallest CP∧¬(S)** ($n=6$): split $0$, merge $1$, adjacent arc $0\to1$.
- **The two $(S'')\setminus\mathrm{CP}$ exceptions** ($n=11$): e.g. arcs $[(0,1),(7,0),(2,1),(1,6),(3,2),(2,5),(4,3),(8,7),(7,10),(9,8)]$ — ¬CP via a **3-cycle** $[8,10]\to[7,1]\to[4,6]\to[8,10]$ enabled by a long second in-branch $4\to3\to2\to1$ of the merge, needing only room 1 below. Shows the exact CP boundary needs cycle-length + second-branch lengths, not just room.

---

## 4. Counterexamples and Edge Cases

### 4.1 Raw 2-SAT is NOT exact (the key self-correction)

- **Refuted claim:** "the 2-SAT relaxation of ORIENT-TO-ACYCLIC is exact, giving a tractable class strictly broader than greedy" (results21 §2, results23 §2).
- **Counterexample:** the **148 realized stuck cycles** (§3.2). On them `exact`=`brute-orientation`=`greedy`=No but raw 2-SAT=**Yes** (false positive).
- **Mechanism:** a stuck cycle is an essential $\ge3$-edge $\Pi$-cycle made *entirely of forced arcs*; no two consecutive forced arcs form a 2-edge cycle, so 2-SAT (seeing only unit+binary clauses) finds the units consistent and misses the length-$L$ cycle.
- **Refined claim:** the **Reformulation Theorem 22.4 stands** (brute=exact, now also on the 148 stuck cycles); the poly algorithm must add a global acyclicity check of the forced sub-orientation. This yields the correct **ORIENT-FPT / `orient_fpt_v2`** (§2.6). The earlier "0 mismatches" only reflected that random $\alpha,\beta$ rarely hit a stuck cycle. *Methodological lesson (the project's non-negotiable standard): always validate against structured/forced **No-instances**, not just random.*

### 4.2 The $\overrightarrow R_{np}$ reconstruction was unfaithful

- **Refuted claim:** "$\overrightarrow R_{np}$ is not 2-SAT-decidable, confirmed via the $K_4$ reduction" (results21).
- **Reality (results23 retraction):** the reconstructed $K_4$ reduction instance is actually a **Yes**-instance (an explicit 90-move legal schedule was verified). So 2-SAT answered Yes *correctly*; no confirmed 2-SAT≠exact boundary instance was obtained from it. `exp41` is **unfaithful** ($K_4$ gives Yes) and must be rebuilt before use as a hardness witness.

### 4.3 The naive structural mirror (M′)⟹NCE is FALSE

- **Refuted claim:** the (S)→(S′) "allow adjacency" relaxation mirrors to NCE, i.e. (M′a) = "no merge⇝split at distance $\ge2$, no saddle" $\Rightarrow$ NCE.
- **Counterexample (FTMR-confirmed, $n=10$):** arcs $[(0,1),(5,0),(0,9),(1,2),(4,1),(2,3),(6,5),(8,5),(7,6)]$; merges $\{1,5\}$, split $\{0\}$, no saddle, single *adjacent* merge→split $5\to0$; yet **NCE=False** (CP=True). Over $n\le 11$: (M′a)∧¬NCE $=26$. Even the combined $(S')\lor(M'a)$ has a satisfies-none member ($n=11$).
- **Refined claim:** the sound combined structural class is **$(S')\lor(M)$, not $(S')\lor(M'a)$**. CP tolerates an adjacent split→merge (Lemma 28.2) but **NCE tolerates no adjacent merge→split** — a sharper CP/NCE asymmetry. A genuine NCE broadening must be interval/branch-length-aware, not a distance relaxation.

### 4.4 "Forest $H$ ⟹ Yes" is FALSE

- **Refuted claim:** a forest conflict graph always yields a Yes-instance.
- **Counterexample:** 1,462 tree No-instances (`exp49_forest.py`). The missing ingredient is **formability** of a bundle (the top-touch $i+m=L_u$).
- **Refined claim:** the **Forest Theorem 27.3** — Yes $\iff$ no **shadow-overtake** edge $(\star)$; every No certified by a single edge.

### 4.5 Other corrected/dead claims

- **R2a (the too-strong form):** "$\operatorname{ord}(a_j)\ge\mu(C)$" (the case-(b) *start* itself above the mean) **fails 2/1362**; the correct inequality is **R2** ($\operatorname{ord}(a_j^+)>\mu$, the *advance* clears the mean). *[results27_dirA].*
- **CP$\iff$(S″) is FALSE** (2 exceptions, §3.4): (S″) is necessary but not sufficient for CP.
- **The per-SCC disjunction (DISJ) gives no broader class** — DISJ$\equiv$global, since the bad structure lives in a single SCC (C1) and multi-SCC multitrees are uniformly CP-local (C1′). *[results01/07].*
- **The "functional blocking-successor" shortcut to a stuck cycle is FALSE** — 1255 multitrees have a PRG-vertex with no blocking successor; the stuck cycle lives on a proper subset (the max-$\mu$ cycle). *[results11].*
- **1-step cautious greedy is insufficient** for the $n=11$ cores (fails the known Yes-witness; the trap is $\ge2$ steps deep). *[results18].*
- **Max-mean LP duality cannot prove R2/SCL** — it yields only the wrong-direction (upper) bound. *[results15/27_dirA; proved dead].*

---

## 5. Reusable Code

The result files describe algorithms and reference experiment scripts (under `experiments/` and `experiments/dir{A,B,C}/`) rather than embedding full listings. The following self-contained snippets are faithful reconstructions of the core algorithms, in the project's conventions (intervals `(s,t)` are PRG vertices; `reach[a]` = set of colours reachable from `a` in $\overrightarrow R$, including `a`; `path(a,b)` = the unique $a\to b$ path).

### PRG arc rule and clean arcs

**Purpose:** the fundamental relation underlying CP/CV/NCE and the blocking subgraph.
**Language/Library:** pure Python.
**Tags:** `#prg`, `#coloring-reconfiguration`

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

**Example usage:**
```python
# R: 0->1->2 a directed path; reach = {0:{0,1,2}, 1:{1,2}, 2:{2}}
# p=[0,2], q=[1,2]:  s(q)=1 in [0,2]  -> arc present
prg_arc((0,2),(1,2), {0:{0,1,2},1:{1,2},2:{2}})   # -> True
```

### Blocking subgraph: enumeration-free CV test (Theorem 27.1)

**Purpose:** decide CV (¬CV $\iff$ blocking subgraph not a DAG) and extract stuck cycles, in $O(|\mathscr P|^2)$ — no cycle enumeration.
**Language/Library:** Python; uses any DAG check (e.g. Tarjan SCC / `networkx`).
**Tags:** `#cv`, `#stuck-cycle`, `#prg`

```python
def successor_on_path(a, b, path):
    """a' = first step on the unique path a -> b (a != b)."""
    return path(a, b)[1]

def blocking_subgraph(vertices, reach, path):
    """Arc p->q iff p->q is clean and p is blocked by q (a^+ in [s(q),t(q)])."""
    arcs = []
    for p in vertices:
        a, b = p
        if a == b:
            continue
        ap = successor_on_path(a, b, path)        # a^+
        for q in vertices:
            if q == p:
                continue
            if is_clean(p, q, reach) and in_interval(ap, q, reach):
                arcs.append((p, q))               # p blocked by q
    return arcs

def satisfies_CV(vertices, reach, path, has_cycle):
    """CV holds  <=>  blocking subgraph is a DAG."""
    return not has_cycle(vertices, blocking_subgraph(vertices, reach, path))
```

**Example usage:**
```python
# satisfies_CV(...) == FTMR's CV verdict on every multitree n<=12 (0 disagreements).
```

### Diagonal conflict and usable-orientation test (Lemmas 22.2, 27.2, 29.1)

**Purpose:** per conflict edge, compute the shared diagonal, classify orientations (forced / free / both-unusable = shadow-overtake No-certificate), and detect merge⇝split spines.
**Language/Library:** pure Python.
**Tags:** `#reformulation`, `#orientation`, `#conflict-graph`

```python
def diagonal(Pu, Pv):
    """Shared colour block of two token-paths Pu, Pv (lists of colours).
    Returns (i, j, m) with conflict cells {(i+s, j+s): 0<=s<=m}, or None."""
    setv = {c: q for q, c in enumerate(Pv)}
    common = [(p, setv[c]) for p, c in enumerate(Pu) if c in setv]
    if not common:
        return None
    common.sort()
    i, j = common[0]
    m = len(common) - 1                  # contiguous & equal-offset (multitree)
    return i, j, m

def orientation_status(Pu, Pv):
    """Classify the conflict edge {u,v}. Lu, Lv are path lengths (= len-1)."""
    d = diagonal(Pu, Pv)
    if d is None:
        return "no-conflict"
    i, j, m = d
    Lu, Lv = len(Pu) - 1, len(Pv) - 1
    u_leads = (i + m < Lu) and (j >= 1)  # usable: formable & ZERO-free
    v_leads = (j + m < Lv) and (i >= 1)
    if not u_leads and not v_leads:
        return "No"          # shadow-overtake (*) : single-edge No-certificate
    if u_leads and v_leads:
        return "free"        # both usable  <=>  merge⇝split spine (Lemma 29.1)
    return "forced"          # exactly one usable
```

**Example usage:**
```python
# Forest Theorem: instance is Yes  <=>  no conflict edge returns "No".
statuses = [orientation_status(P[u], P[v]) for (u, v) in conflict_edges]
forest_verdict = "No" if "No" in statuses else "Yes"   # exact when H is a forest
```

### Sanity check: reformulation beats greedy; ORIENT-FPT beats 2-SAT (from `tmp/INSTRUCTIONS.md`)

**Purpose:** end-to-end regression confirming the reformulation/FPT are correct where greedy and raw 2-SAT fail.
**Language/Library:** project venv + `tools/`, `experiments/`.
**Tags:** `#validation`, `#orientation`, `#fpt`

```bash
PYTHONPATH=. venv/bin/python -c "
from tools.recolor import Recolorability, Instance, exact_reachable
from experiments.exp37_orient import solve_by_orientation
from experiments.exp38_twosat import solve_by_2sat
from experiments.exp48_fpt import orient_fpt
R = Recolorability(*__import__('experiments.exp01_falsify', fromlist=['load_dot'])
                    .load_dot('data/n11_none/others/others_9.dot'))
ge = [(i,(i+1)%5) for i in range(5)]                 # a realized stuck cycle (truth No)
s  = Instance(5, ge, (7,10,8,2,4), (6,3,2,9,0), R)
print('exact', exact_reachable(s), '2sat', solve_by_2sat(s), 'fpt', orient_fpt(s))
# expected: exact False (No)  2sat True (WRONG)  fpt False (correct)
"
```

---

## 6. Open Questions and Future Directions

Ranked by leverage (each unlocks the most downstream results).

1. **Prove (R2)** — the single PRG-local inequality "$\operatorname{ord}(a_j^+)>\mu(C)$ at every case-(b) vertex" (margin $\ge1/k$). It $\Rightarrow$ SCL $\Rightarrow$ **CV-redundancy becomes a full theorem**. *Hard because* it is a genuine global averaging statement (max-mean potentials proved dead); handles are Lemma 27.2 (case-(b) start is a split, near-max) and closing the finite $r\in C$ edge case of Theorem 27.4.
2. **Test the synthesis conjecture: stuck cycles (A's blocking subgraph $B$) $=$ clean-restricted free-edge $\Pi$-cycles (C's $\mathcal F$).** Cheap and computational (`exp50_blocking.py` cycles vs `exp52_fpt_v2.py` $\mathcal F$-cycles). If true it **merges A's SCL machinery with C's proved cut-edge/forced-edge reductions** and hands B's Open 28.A a handle.
3. **Prove "single-spine ⟹ P"** (one linear order on the spine-crossers), then "bounded-spine ⟹ P" via spine interaction — the first rigorous **beyond-greedy P-class**. *Interesting because* it certifies a class strictly beyond CP∨NCE; the small satisfies-none $\overrightarrow R$ ($\le4$ spines) are the target. Wire CP∨NCE-membership against spine-capacity over $n\le 11$ to exhibit the certified exhibit.
4. **Prove (S′)⟹CP (Open 28.A)** — equivalently a ¬CP $\Rightarrow$ (R2)-family certificate — via the orientation/diagonal lens on the realized cycle instance. *Hard because* the witnessing split⇝merge is **not locally bounded** ($\le95.6\%$ localization): it needs a global return-path argument. Yields both (S′)⟹CP and the exact CP boundary (generalize (R2) to a certificate family indexed by cycle length $k\ge3$).
5. **The true NCE broadening** — *not* a merge⇝split distance relaxation (proved false). Look for an adjacency-rigid room/second-branch condition, using C's spine geometry (a merge→split spine governs both NCE-failure and orientation-hardness).
6. **Prove CC** ($\lnot\mathrm{CP}\wedge\lnot\mathrm{NCE}\Rightarrow\lnot\mathrm{NSE}$) via the alignment lemma A1′, now with the blocking-subgraph handle on the stuck sub-cycle. Also prove **C1/C1′** (the parallel two-SCC structure) and **B1** ($L\le c|S|$, $c\approx1.25$, makes the falsification scan conclusive). A single greedy-decidable satisfies-none multitree would *refute* CC and itself be a broader tractable class — none found to $n=13$.
7. **Build a faithful $\overrightarrow R_{np}$ instance** (large non-3-colourable $G$) and confirm its spine capacity / conflict-feedback grows with the embedded instance size — the NP-hard side of the dichotomy. (`exp41` is unfaithful; rebuild and verify move-by-move with `exp45`.)
8. **Provably-exact poly-in-$f$ forest sub-solve** — replace the $2^{|\mathcal F|}$ brute in `orient_fpt_v2` by a segment contraction over free non-bridge edges (forced edges as fixed walls), so "bounded conflict-feedback $\Rightarrow$ poly" becomes a theorem rather than empirically-complete (currently $0/\sim 6{,}900$).
9. **Decide the orientation parameters' boundedness structurally** — characterize when spine capacity is bounded for a fixed $\overrightarrow R$ over all $G$ (the conjectured P↔bounded-spine dichotomy).

---

## 7. References and Sources

- **[Osawa, 2020]** *Coloring Reconfiguration Problems and Their Generalizations.* — NP-hardness of $k$-Recoloring under a general polytree $\overrightarrow R$; poly-time when $\overrightarrow R$ is an arborescence. (Cited in `problem.md`.)
- **[Fuji, Ito, et al., 2022]** *Algorithms for coloring reconfiguration under recolorability digraphs.* — linear-time solvability under multitrees satisfying condition (S) "merges precede splits". (Cited in `problem.md`.)
- **[Urakawa, research note]** `docs/research_note.tex` — the unpublished note defining the greedy algorithm, the path-relation graph $\mathscr P_{\overrightarrow R}$, conditions (PR), (NTC), (DAG), (CP), (CV), (NCE), Theorems 1–6, Lemma 3 (greedy exact on cycle graphs), and the change-of-path-relation lemmas L1/L2 (CPR1/CPR2). The NP-complete 30-vertex polytree $\overrightarrow R_{np}$ is from §np-comp. `[citation needed: formal venue]`.
- **FTMR library** (`docs/CLAUDE_FTMR_INTERFACE.md`) — independent C++ oracle for CP/CV/NCE, used to cross-validate every structural claim; `./FTMR/build/tools/ftmr_check`, and the C++ `search` enumerating tree orientations.
- **nauty** (`nauty-gentreeg`, `nauty-listg`) — exhaustive generation of unlabelled trees for $n\le 13$.
- **Internal result log** `results/results01.md`–`results31_parallel_synthesis.md`, direction files `results{27..30}_dir{A,B,C}.md`, reports `REPORT_dir{A,B,C}.md`; experiment code under `experiments/` and `experiments/dir{A,B,C}/` (key tools: `exp37_orient`, `exp48_fpt`, `exp47_realize`, `exp50_blocking`, `exp52_fpt_v2`, `exp32_decomp`, `exp34_structural2`, `exp35/36`).
