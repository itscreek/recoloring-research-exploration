# Graph Theory Research Report — Session 7 (2026-07-06/07)

*Subject: $k$-Recoloring under $\overrightarrow{R}$-recolorability multitree constraints.
Synthesized from `results/results05.md`–`results09.md` and experiments `exp13`–`exp22`.
Companion to `report_research_session_6.md`; the live frontier is `research_note.md`
(§4.6 carries this session's state).*

---

## 1. Research Overview

**Goal at session start.** Close the short-spine program: prove the two static lemmas
L1/L2 (equivalently BG-completeness — Yes ⟺ PR ∧ no-dead ∧ $\Pi_{bg}$ acyclic — for
short-spined multitrees), turning the proved backtracking safe-peeling procedure into the
first certified beyond-greedy polynomial class.

**What actually happened.** Direct adversarial stress of the lemma *statements* (not
verdicts) falsified the program's foundations one by one, and the falsification
machinery matured into an NP-hardness reduction:

1. The inherited sharpening "web-⊆-minimal picks are safe" — **false** (core inflation
   by non-visitor exit-leaders).
2. **BG-completeness — false** (the 14-token H configuration; results05).
3. **Closure+2-SAT — incomplete** (ternary traps; exp17-T4).
4. **Local confluence / deterministic peeling — false** (exp18).
5. **Theorem: Recoloring under a FIXED 18-colour single-short-spine multitree $R^*$ is
   NP-complete** — a fully explicit, machine-verified 3-SAT reduction with a rigorous
   proof (results06/07).
6. The saddle ($M=0$) case briefly looked safe (results08: naive saddle traps
   self-block in $\Pi_{bg}$), but the **diverger-routed redesign** transplanted
   everything: an **8-token saddle-H** (`exact_reachable`-confirmed) refutes
   BG-completeness at $M=0$ and the reduction goes through on a ≈19-colour saddle
   $R^*_0$ (results09). **L2 is false in every regime; L1-saddle stays proved but never
   implied polynomiality.**

**Outcome in one line.** The short-spine poly conjecture is dead at every corridor
length; in its place stands an NP-completeness theorem for fixed small multitrees with
maximally simple corridors, a precise mechanical account of *why* (conditional-invisible
relay cycles = "traps"), and a new, sharply localized frontier: the **road-profile
hosting threshold** (~11/15/19 colours for trap/H/reduction), just above all known
satisfies-none exemplars.

---

## 2. Established Mathematical Facts

### 2.1 The counterexamples

- **H ($M=1$, 14 tokens, $k=25$)** [results05, `exp14`]: PR ∧ no-dead ∧
  $\Pi_{bg}$-acyclic, yet No (`brute_orient` = `exact_reachable` = No). Every
  Dep-minimal visitor is an unsafe strander of the unique free pair; each orientation
  closes a relay $\Pi$-cycle. Mechanism: (i) strander webs reach both members' $T$'s via
  same-exit handoff → road handoff → diverger relay; (ii) **side-entrances at first
  exit cells inject foreign Deps into the Dep-side of a web without touching its
  T-side** (Dep-minimality killed invisibly); (iii) kill-chains bottom out at stranders.
- **saddle-H ($M=0$, 8 tokens, $k=19$)** [results09, `exp22`-T2]: same invariants, No,
  `exact_reachable`-confirmed. $G$ = two 5-cycles sharing the free-pair edge.
- **WEBMIN counterexample** (8 tokens) [exp13]: a web-⊆-minimal Dep-minimal visitor
  that is unsafe (stranded tokens' cores inflated by an entrant and an exit-parker).
- **2-SAT-fooling instances** at $M=1$ (102 tokens, exp17-T4) and $M=0$ (78 tokens,
  exp22-T4): truth No, closure+2-SAT says Yes.
- **Confluence violations** (exp18): deterministic safe-peeling wrong on 9 reduction
  instances; backtracking peeling remains correct (and exponential).

### 2.2 The trap algebra (the constructive core; `tools/gadgets.py`)

Free pair = two tokens on different entry and exit roads, exiting at depth 1;
orientation = boolean. **Half-gadget** = an all-forced $\Pi_{bg}$-path
- $M=1$: $T(\mathrm{src})\leadsto\mathrm{Dep}(\mathrm{dst})$ via
  $f$ (same-exit front), $d$ (diverger at a depth-0 side split), $q$ (deep crosser),
  $z$ (side-entrant at dst's first exit cell);
- $M=0$: $A(\mathrm{flw})\leadsto\mathrm{Dep}(\mathrm{dst})$ via $g$ (diverger behind
  flw), $m$ (deep road-mate), $z$ (entrant) — entered only through the pair's own hop.

**k-ary trap** blocking one orientation-combo of $k$ disjoint pairs = $k$ halves in a
cycle. **Chaining law**: $\Pi$-paths pass through a pair only via its σ-oriented hop
($\mathrm{Dep}(\mathrm{ldr})\to T(\mathrm{flw})$, resp. $\to A(\mathrm{flw})$); never
$\mathrm{Dep}\to T/A$ inside a token. Hence **infeasibility of σ ⟺ a cycle in the
agreement digraph $D_\sigma$** (arcs = trap-consecutive pairs whose blocked polarities
agree with σ). Naive clause-traps stitch across shared variables (exp18 — unsound);
**private eq-linked occurrence copies** kill stitching because eq-arcs fire only under
disagreement (immediately blocked 2-cycles).

### 2.3 The theorem (results07; fully proved)

> **Recoloring under the fixed 18-colour single-short-spine polytree $R^*$ is
> NP-complete.** ($R^*$: two entries, one relay road with a depth-0 side split,
> corridor $x\to y$, two depth-4 exit roads with first-cell entrants.)

Proof components: the six-row conflict catalogue (machine-asserted on 46 instances /
2,325 halves, `exp20`); an explicit **level function** proving $\Pi_{bg}$ acyclic;
a **cycle-classification lemma** (every $\Pi(\sigma)$-cycle alternates hops and
half-paths; the $T(\mathrm{ldr})\to A(\mathrm{flw})$ free arcs are unusable in cycles);
the $D_\sigma$ equivalence; and per-clause decomposition under copy-consistent
satisfying σ (eq-arcs silent; a satisfied clause contributes ≤1 isolated arc).
Verification: all $2^{\#\text{pairs}}$ orientations of 7 tiny formulas match prediction
exactly; yes-side on 30 random satisfiable 3-SAT formulas; NP-membership via the
Reformulation Theorem. The $M=0$ transplant (results09) has all gadget-level tests
verified; the formal rewrite of the proof is mechanical ($A/\mathrm{Dep}$ for
$T/\mathrm{Dep}$).

### 2.4 What survives

Backtracking safe-peeling (proved, session 6) — correct on every counterexample;
P1–P4; L1-saddle; necessity of the three bg-checks; the greedy class CP∨NCE and (S).
The in-closure of webs (every in-neighbour of a web member is in the web) plus P1
yields sharp structural facts used throughout (e.g. y-stranded tokens have no visitor
exit-leaders).

---

## 3. The new frontier: the hosting threshold

Compressed variants put a unary saddle trap within **~11 colours**, a saddle-H within
**~15**, the reduction within **~18–19**. All satisfies-none $n\le12$ exemplars
($k\le12$) sit *below* the H-threshold — which retroactively explains why >1.6M random
and exhaustive-small-graph instances never contradicted BG-completeness: **the
obstructions require composed deep gadgets, and the exemplar multitrees are too small
to host them.** Open questions, ranked (= research_note §10.0): exact minimal hosting
profiles; whether every sub-threshold multitree is poly (is the bg-check complete
there?); transplant-verify $R^*_0$; minimize $R^*$; unified write-up.

---

## 4. Corrected / dead claims from this session (do not repeat)

- BG-completeness (any corridor length); L1 at $M=1$; L2 everywhere; WEBMIN;
  closure+2-SAT exactness; local confluence; the "parking dichotomy" (corridor internal
  cells as the hardness resource); "spine count/corridor length is the dichotomy
  parameter". The naive direct 3-SAT reduction (no copies) is unsound. exp21's
  Dep-entered saddle halves self-block — only the exp22 diverger-routed design works.
- Methodological: random + exhaustive-small-graph verification is insufficient for this
  problem; conjectures must also face **composed adversarial gadgets**
  (`tools/gadgets.py`). This is now part of the project validation standard (CLAUDE.md).

---

## 5. Reusable Code

- `tools/peel.py` — PeelState (events/webs/safety/Dep-minimality, in-closed webs),
  peel with properness assertions, `peel_solve`, `peel_tree_verdicts` (the proved
  backtracking decider).
- `tools/roadgen.py` — road-geometry $R$ generator; role-typed samplers; the
  R_test-style motif generator with entrant-relay/nesting extensions.
- `tools/gadgets.py` — `Builder` (private roads), `SharedBuilder` (fixed $R^*$);
  free pairs, halves, `block_unary/binary`, k-ary traps via `block_kary` pattern,
  `link_eq`; `combo_report` (exhaustive per-instance semantics verifier) and
  `pin_choice`.
- `experiments/exp22_saddle_traps_v2.py` — `SaddleV3` (fixed saddle $R^*_0$).
- Regressions to run on any new claim: `exp14` (H), `exp22` T2 (saddle-H),
  `exp19` (reduction batch), plus session-6's `exp10` ($R_{test}$) and stuck cycles.

## 6. Provenance

- results05 (H, BG-refutation), results06 (trap algebra, 2-SAT incompleteness,
  verified reduction, $R^*$), results07 (the NP-completeness proof), results08
  (saddle self-blocking — conjecture superseded same-day), results09 (saddle-H,
  transplanted hardness, hosting threshold).
- Experiments exp13–exp22 as described; all ground truths cross-checked against
  `brute_orient` (≡ `exact_reachable`, re-validated on H and saddle-H directly).

---

## 7. Addendum (2026-07-07, continuation): the exemplars themselves fall

After the main arc, the session continued into the exemplar-level frontier
(results10–13, exp23–exp27):

1. **Hosting census** (exp23, results10): profile-level check suggested no
   $n\le12$ exemplar hosts an H — **wrong**, because two mechanisms were missed:
   chain-route relays and, decisively, the **saddle end-plug relay** (a
   $(\cdot\to c)$-plug led by a pair member gates the deep entry road).
2. **others_215 falls** (results12, exp26): an 8-token, `exact_reachable`-confirmed
   BG-counterexample on an original $n=12$ satisfies-none exemplar, found by tracing
   a capability-witness path in the **shape-event digraph** $\Delta(R)$.
3. **The H-synthesizer** (exp27, results13): per free-pair shape, test direct
   partner reachability $A(q)\leadsto\mathrm{Dep}(p) \wedge A(p)\leadsto\mathrm{Dep}(q)$
   in $\Delta(R)$, sample randomized witness paths, instantiate and verify.
   **Verified BG-counterexamples on 66/142 single-spine $M\le1$ exemplars,
   including n11/others_5,6,7,8** (10 tokens, exact-confirmed). The intermediate
   escape-safety classification (results11, exp25) was wrong and is retired.
4. Frontier after the addendum: poly-candidates = the 76 no-H exemplars +
   multi-spine/$M\ge2$ (unanalyzed); all found H's are decided correctly by
   closure/unit-propagation, so the open hardness question is ternary-trap
   composability on the H-carriers, and the open poly theorem is
   "no partner-path pair-shapes ⟹ BG-complete".

Methodological coda: three successive "safe" classifications (road-profile census,
escape-safety, and the original 1.6M-instance verification) were each overturned by
*constructive* search guided by finer structure. The project's validation standard
now requires exp27-style guided synthesis against any tractability conjecture.
