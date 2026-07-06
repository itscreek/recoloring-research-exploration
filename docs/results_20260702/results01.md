# results01 — Session 2026-07-02: infrastructure validation, spine census, corridor observation

## Objective

(1) Rebuild and validate the orientation-reformulation machinery from
`docs/report_research_session_1_5.md` (this session directory started empty).
(2) Census the merge⇝split **spines** and their **corridors** for all satisfies-none
$n=11$ polytrees and for the NP-hard $\overrightarrow{R}_{np}$, to pick the
beyond-greedy tractability target.

## Method

- `tools/orient.py` (new): token paths, diagonals (Lemma 22.2 asserted at runtime),
  usable orientations, bundles, precedence digraph $\Pi$ (position-0 milestones dropped =
  ZERO super-source), `brute_orient` = ORIENT-TO-ACYCLIC by exhaustive orientation search.
- `experiments/exp01_validate_infra.py`: the validation suite.
- Regenerated the 9 satisfies-none $n=11$ polytrees via
  `./FTMR/example/find_tractable_polytrees.sh 11 --save O` (search counts match Table 1
  of `problem.md` exactly: 240220 CP / 236632 CV / 240577 NCE / 9 none).
- `experiments/exp02_spine_census.py`: spines, corridors, entries/exits;
  $\overrightarrow{R}_{np}$ transcribed from `docs/research_note.tex` §np-comp
  (30 colours, 29 arcs, underlying tree asserted).

## Observations

### Validation (all pass)

1. FTMR vs `PRGAnalyzer` agree (CP,CV,NCE)=(F,F,F) on all 9 `others_*`.
2. `brute_orient` == `exact_reachable` on **1020** random instances
   (760 Yes / 260 No) across others_1..9, an arborescence, a path, 6 random polytrees —
   0 mismatches. (Reconfirms Reformulation Theorem 22.4 on fresh code.)
3. **52 realized stuck cycles** (from the blocking subgraph, research_note §9):
   `exact`=`brute_orient`=`greedy`=No on all; the naive pairwise 2-SAT relaxation says
   Yes on **52/52** — the documented false-positive regression is reproduced exactly.
4. The known `others_9` witness ($G=C_9+$chord$(0,4)$, $\alpha=[1,10,2,4,5,10,8,4,7]$,
   $\beta=[3,2,9,0,6,3,9,0,6]$) is valid **only** under my regenerated `others_9` and is
   Yes under both `exact` and `brute_orient` ⟹ vertex labels match prior sessions.

### Spine census [computational fact]

| $\overrightarrow{R}$ | spines (merge,split) | corridors | max internal cells | status |
|---|---|---|---|---|
| others_1,2,5,6,7,8 | exactly one, a **saddle** $(10,10)$ | $[10]$, $M=0$ | 0 | satisfies-none |
| others_9 | exactly one, $(10,8)$ | $[10,8]$, $M=1$ | 0 | satisfies-none |
| others_3, others_4 | two, nested: $(10,0)$, $(10,10)$ | $[10,0]$ $M=1$; $[10]$ $M=0$ | 0 | satisfies-none |
| $\overrightarrow{R}_{np}$ | three: $(c_\ell,c_\ell)$, $(c_\ell,c_r)$, $(c_r,c_r)$ | main corridor $c_\ell\to c_2\to c_1\to c_0\to c_r$, $M=4$ | **3** | NP-hard |

Entries/exits: each `others_*` spine has exactly 2 entries and 2 exits;
$\overrightarrow{R}_{np}$'s main corridor has 4 entries ($c_{V_i}^s$) and 5 exits.

### Structural observation [reading of the $\overrightarrow{R}_{np}$ reduction]

In the NP-hardness proof, all original vertices $v\in V(G)$ have token path
$c_{V_i}^s \to c_\ell \to c_2 \to c_1 \to c_0 \to c_r \to c_{V_i}^t$: they all **cross the
main corridor**, and edges of $G$ between different $V_i$-classes are **free** edges over
that corridor. The 3 internal cells $c_2,c_1,c_0$ are exactly the 3 colours of the
planar-3-colouring reduction — internal corridor cells act as "parking spots", and
adjacent tokens parked inside must occupy distinct cells. **The NP-hard exhibit needs
internal corridor cells; every known empirically-P satisfies-none $\overrightarrow{R}$
has none (all corridors have $M\le 1$).**

Also: spine **count** cannot be the dichotomy parameter (others_3/4 have 2 spines and are
empirically P; $\overrightarrow{R}_{np}$ has 3 and is NP-hard) — and corridor length alone
cannot imply hardness ((S)-multitrees may contain arbitrarily long corridors and are
linear-time solvable). The conjectured boundary must combine corridor internal length
with the surrounding structure.

## Conclusions

- Infrastructure is trustworthy (validated to the project standard, including
  structured No-instances).
- **Session target fixed:** prove poly-time decidability for multitrees whose spine
  corridors have no internal cells, starting with the **single saddle spine** case
  ($M=0$; covers others_1,2,5,6,7,8) — each proved instance class is a certified
  **beyond-greedy** tractable class, since these $\overrightarrow{R}$ are ¬CP∧¬NCE.

## Next steps

1. Formalize the single-saddle orientation problem (tokens crossing one shared colour
   $c$; free edges = G-adjacent crossers on distinct in/out branches; occupancy-interval
   disjointness over a forced background).
2. Implement candidate poly algorithms (forcing closure; closure+2-SAT; closure+
   topological completion) and adversarially test against `brute_orient`/`exact`,
   searching specifically for **essential ≥3-free-arc mixed cycles** — the pattern that
   would break 2-SAT-style algorithms.
3. Then: prove the surviving candidate, or convert a counterexample into a hardness
   gadget.
