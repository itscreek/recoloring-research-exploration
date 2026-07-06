# results10 — Hosting census: no known satisfies-none multitree ($n\le12$) can host an H; the sub-threshold conjecture is coherent

*Session 2026-07-07. Experiment `exp23_hosting_census.py`.*

## Objective

Make the new frontier statement precise: check all 247 satisfies-none exemplars
(9 at $n=11$, 238 at $n=12$) against the road profiles required by the known
(compressed, $z$-less) trap gadgets of results06–09.

## Method

Per spine $(x,y)$: entry roads (maximal in-paths into $x$) with side-split depths;
exit roads (maximal out-paths from $y$) with depths. Requirements checked:
free pair (≥2 entries, ≥2 exits of depth ≥2); half (an entry road of depth ≥3 with a
depth-0 side split + a dst exit road of depth ≥3); H (halves against both
orientations: two deep exits, and for $M=0$ two deep split-entries).

## Result

| capability | count / 247 |
|---|---|
| hosts a free pair | 10 |
| hosts a single half (unary trap) | **2** (n12/others_215, n12/others_217 — both saddle spines, profile $(M{=}0,\,2\,\text{entries},\,2\,\text{exits},\,1\,\text{deep-split-entry},\,1\,\text{deep exit})$) |
| hosts an H (BG-counterexample) | **0** |
| hosts the full reduction | 0 |

**No satisfies-none multitree with $k\le12$ can host an H under the known gadget
designs.** This retroactively explains the entire >1.6M-instance verification history,
and makes the following well-posed:

> **Sub-threshold conjecture [new].** Every multitree that cannot host an H (in
> particular every satisfies-none $\overrightarrow{R}$ with $k\le12$) satisfies
> BG-completeness — i.e. the bg-check (PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic) decides it in
> polynomial time. More cautiously: the H-hosting profile (a poly-checkable road
> condition on $\overrightarrow{R}$) is the P/NP-hardness dichotomy line for
> multitrees beyond CP∨NCE.

## Priority targets

1. **others_215 / others_217** — the only exemplars hosting a single half: unary traps
   alone produce Yes-instances (one orientation forced through a conditional relay),
   so BG-completeness is *not* immediately threatened, but these two are now the most
   dangerous exemplars: stress them with half-augmented adversarial instances (the
   `exp13` machinery + a targeted half-builder on their actual roads) before trusting
   the conjecture.
2. Close the gap between the necessary profile (this census) and sufficiency: prove
   that hosting-an-H is genuinely necessary for a bg-invisible No (i.e., in non-hosting
   multitrees every No is caught by the bg-check) — this is the conjecture's proof
   obligation, and the census defines its exact scope.

## Caveat

The census is against the KNOWN gadget mechanisms. A genuinely different
conditional-invisible obstruction would evade it; the conjecture's value is that it is
now falsifiable by a targeted search (grow the gadget family, re-run the census logic).
