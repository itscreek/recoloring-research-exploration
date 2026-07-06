# results05 — **BG-completeness is FALSE**: the H counterexample (single short spine, $M=1$)

*Session 2026-07-06/07. Experiments: `exp13_lemma_stress.py`, scratch scripts
(`h_config.py`, `h_min.py` — to be archived as `experiments/exp14_h_config.py`).*

## Objective

Close the two open lemmas L1 (safe-pick existence) / L2 (invariant preservation) of the
short-spine program, which together were equivalent to **BG-completeness**:

> For short-spined $\overrightarrow{R}$: $(G,\alpha,\beta)$ Yes $\iff$ (PR) $\wedge$ no dead
> conflict edge $\wedge$ $\Pi_{bg}$ (chains + forced bundles) acyclic.

## Method

Direct adversarial stress of the lemma *statements* (not verdicts) on role-generated road
geometry (`tools/roadgen.py`: entry/exit roads, depth-0 side-splits, side-entrances at
first exit cells, relay motifs), plus a structural analysis of $\Pi_{bg}$-webs:

1. **In-closure**: webs $W(v)=\operatorname{anc}(\mathrm{Dep}(v))$ contain every in-neighbour
   of every member. With P1 (no foreign Deps in Dep-minimal webs) this sharply constrains
   which events can enter a web (arc catalogue, results06-to-come).
2. Searches falsified the inherited sharpening **"web-$\subseteq$-minimal picks are safe"**
   (first counterexample: stranded tokens' cores inflated by non-visitor exit-leaders), and
   exposed the descent structure: kills (foreign-Dep injections) always bottom out, so the
   adversary's only route to $\lnot$L1 is *making every Dep-order-minimal visitor an unsafe
   strander*. Hand-constructing exactly that yielded **H**.

## The counterexample H (minimized, 14 tokens, $k=25$)

**$\overrightarrow{R}_H$** (single spine $(x,y)$, corridor length $M=1$; short-spined —
in fact every spine is $(x,y)$):

- entries into $x$: $f^1_0$, $f^2_0$, and two long roads
  $f^3_3\to f^3_2\to f^3_1\to f^3_0\to x$, $f^4_3\to\dots\to f^4_0\to x$ with depth-0
  side-splits $f^3_0\to s^3_0$, $f^4_0\to s^4_0$;
- corridor $x\to y$;
- exits $y\to a_0\to a_1\to a_2\to a_3$, $y\to b_0\to\dots\to b_3$, $y\to c_0$, with
  **side-entrances at the first exit cells**: $ca_0\to a_0$, $cb_0\to b_0$.

**Tokens** (name: $\alpha\to\beta$) and **$G$**:

| token | path | role |
|---|---|---|
| $u_1$ | $f^1_0\to a_1$ | free-pair member |
| $u_1'$ | $f^2_0\to b_1$ | free-pair member |
| $z_a$ | $ca_0\to a_2$ | entrant, exit-leads $u_1$ |
| $z_b$ | $cb_0\to b_2$ | entrant, exit-leads $u_1'$ |
| $f^3_s,f^3_t$ | $f^3_0\to a_0$, $f^3_0\to b_0$ | fronts (led by $u_1$, $u_1'$) |
| $d_3$ | $f^3_1\to s^3_0$ | diverger relay |
| $p_2$ | $f^3_2\to c_0$ | **strander 1** |
| $u_2$ | $f^3_3\to a_3$ | deep $a$-road visitor, front-led by $p_2$, exit-leads $z_a$ |
| $f^4_s,f^4_t,d_4,p_2',u_2'$ | mirror on road $f^4$, $u_2'\!: f^4_3\to b_3$ | **strander 2** cluster |

$E(G)$: $\{u_1,u_1'\}$ (the unique **free** pair), $\{u_1,z_a\},\{z_a,u_2\}$,
$\{u_1',z_b\},\{z_b,u_2'\}$, $\{p_2,d_3\},\{d_3,f^3_s\},\{d_3,f^3_t\},\{u_1,f^3_s\},
\{u_1',f^3_t\},\{p_2,u_2\}$, and the mirrored $f^4$-cluster edges. All other conflict
pairs are forced, none dead.

## Machine-verified facts

| check | result |
|---|---|
| $\overrightarrow{R}_H$ spines | exactly $[(x,y)]$, $M=1$ (single-short-spine) |
| (PR) | holds |
| dead edges | none |
| $\Pi_{bg}$ | **acyclic** |
| `brute_orient` (ORIENT-TO-ACYCLIC) | **No** |
| `exact_reachable` (independent BFS ground truth) | **No** |
| closure + 2-SAT (exp03 candidate) | **No** (unit propagation: each orientation of the free pair closes a $\Pi$-cycle) |
| safe-peeling diagnosis | Dep-minimal $=\{p_2,p_2'\}$, both unsafe (both strand $\{u_1,u_1'\}$ at $y$); **no safe pick** $\Rightarrow$ peeling answers No (correct) |

**Hence: PR $\wedge$ no-dead $\wedge$ $\Pi_{bg}$-acyclic does NOT imply Yes. BG-completeness
is false, already for single-short-spine multitrees. Equivalently, lemma L1 is false**
(the instance satisfies the invariants and has a free edge, but no safe Dep-minimal pick
exists). The 18-token variant with a third strander cluster ($w_1$ behind a diverger on its
own road) behaves identically.

## The certificate: two relay $\Pi$-cycles

With $u_1$-leads (bundle arcs $T(u_1)\to A(u_1')$, $\mathrm{Dep}(u_1)\to T(u_1')$):

$$T(u_1')\xrightarrow{\text{x-handoff}} A(f^3_t)\to (d_3\,@\,f^3_0)\to (p_2\,@\,f^3_1)
\leadsto \mathrm{Dep}(p_2)\xrightarrow{\text{front-lead}} T(u_2)\to \mathrm{Dep}(u_2)
\leadsto (u_2\,@\,a_1)\to (z_a\,@\,a_0)\to (z_a\,@\,a_1)\to \mathrm{Dep}(u_1)
\to T(u_1')\quad\text{— cycle.}$$

With $u_1'$-leads: the mirrored cycle through $f^4_s, d_4, p_2', u_2', z_b$. Both
orientations blocked $\Rightarrow$ No, while $\Pi_{bg}$ alone (which omits free bundles)
stays acyclic.

## Mechanism (why 1.6M instances missed it)

1. **Stranding**: a strander's web reaches $T$-events of both free-pair members through
   the R_test relay (same-exit handoff $T(u)\to A(f)$, road handoff $A(f)\to$ diverger
   chain, diverger $\to$ strander's own chain). One strander makes "peel me first"
   infeasible but leaves the *stranded tokens* as safe picks.
2. **The kill**: a **side-entrance at the first exit cell** ($z_a$) injects a foreign
   Dep ($\mathrm{Dep}(u_2)$) into the *Dep-side* of $u_1$'s web **without touching its
   T-side** (the arc lands in $\mathrm{Dep}(u_1)$'s in-arcs, not $T(u_1)$'s). This
   destroys $u_1$'s Dep-minimality while keeping the strander's web Dep-free. (A direct
   deeper same-exit crosser adjacent to $u_1$ would instead put its Dep into
   $\operatorname{anc}(T(u_1))\subseteq W(\text{strander})$ and destroy the *strander's*
   Dep-minimality — this decoupling is exactly why side-entrances at the first exit cell
   already broke the Arrival Lemma in session 6.)
3. **Closing the loop**: the killers $u_2,u_2'$ would themselves be safe Dep-minimal
   picks, so each is front-led by a second strander ($p_2$, $p_2'$) sitting behind a
   diverger relay on the killer's own entry road — making the Dep-minimal set consist of
   unsafe stranders only. The kill-chains cannot cycle (the must-depart-before order is a
   sub-order of $\Pi_{bg}$-reachability), so *some* gadget must sit at the bottom — and a
   strander can.
4. Random/motif samplers never assembled this doubly-nested 14-token structure; the
   exhaustive scans were on 3–4-vertex $G$.

## What survives, what dies

- **Dead**: BG-completeness; L1; the near-linear bg-only algorithm (`solve_bg_only`);
  the "web-$\subseteq$-minimal picks are safe" sharpening (separate counterexample, 8-token,
  found by `exp13`-search before H).
- **Alive (proved, unaffected)**: necessity of the three bg-checks; P1–P4; the
  **backtracking safe-peeling procedure is still a correct decision procedure** (it answers
  No on H via "no safe pick", justified by P3); L1 for saddles ($M=0$) is *not*
  contradicted (H is essentially $M=1$: the strand cell is $y$ — whether a saddle analogue
  exists is now an open question).
- **Alive (empirical, now the frontier)**: closure+2-SAT correctly decides H; local
  confluence of safe picks (exp12) — the remaining poly-time route for single-short-spine.

## Next steps

1. Archive H as `experiments/exp14_h_config.py` (regression: any proposed
   characterization/algorithm must answer No on H).
2. **Attack closure+2-SAT**: build an H2 with *three or more* free pairs in a cyclic
   stranding structure (ternary interaction) to test whether pairwise reasoning is also
   incomplete. If yes → single-short-spine may be NP-hard (!!); if unbreakable → the
   repaired characterization is closure-based.
3. Re-examine the saddle case: does an H-analogue exist for $M=0$ (strand at the single
   cell $c$)? The results03 argument (S4) says saddle strandings force same-road pairs —
   check whether the kill/side-entrance mechanics circumvent it.
4. Stress confluence on H-neighbourhoods where safe picks exist.
