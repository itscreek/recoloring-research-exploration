# results13 — The H-synthesizer: verified BG-counterexamples on 66/142 exemplars, including four of the original $n{=}11$ polytrees (others_5–8)

*Session 2026-07-07 (final). Experiment `exp27_h_synthesizer.py`. Supersedes the
classification claims of results11/12 (exp25's "escape-safety" was the wrong condition).*

## The tool

For a single-spine $M\le1$ multitree, the operative per-pair-shape condition is
**direct partner reachability** in the shape-event digraph $\Delta(R)$:
$$A(q)\leadsto_\Delta \mathrm{Dep}(p)\quad\wedge\quad A(p)\leadsto_\Delta \mathrm{Dep}(q).$$
`exp27` samples multiple randomized witness paths per direction (shortest paths usually
fail: routing a segment through the pair token's own chain, or using c-crossing
deliveries, concatenates the segments into a $\Pi_{bg}$-cycle), instantiates one token
per same-shape run, wires $G$ along the bundle arcs, and **machine-verifies**: proper ∧
PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic ∧ exactly one free pair ∧ `brute_orient` = No
(+ `exact_reachable` for $n\le10$).

## Results

- **66 of 142** single-spine $M\le1$ satisfies-none exemplars carry a **verified H**
  (an invariant-satisfying No-instance): BG-completeness is refuted on each.
- Among them: **n11/others_5, 6, 7, 8** (10 tokens each, `exact_reachable`-confirmed;
  $G$ = two cycles sharing the free-pair edge, tokens ≈ pair + end-plug at the saddle +
  two relay chains) — four of the nine original $n=11$ satisfies-none polytrees.
  E.g. others_5: pair $\{(1{\to}0),(5{\to}4)\}$, relays through $(1{\to}10)$ (plug),
  $(9{\to}7),(3{\to}2),(6{\to}8)$ ×2, $(10{\to}0)$.
- The remaining 76 exemplars: no 1-pair H found within the search budget — either
  genuinely BG-complete or requiring richer obstruction shapes; **their status is open**
  (the correct poly-candidate set, replacing all previous censuses).
- exp25's escape-safety condition is **retired**: it flagged only 8 exemplars, while 66
  carry verified H's (its capability factorization src∧tgt per member does not capture
  partner-path existence). The synthesizer is now both classifier and certifier.

## Reflections

1. The BG-completeness era's empirical basis is fully explained: all previous
   verification (exhaustive $C_4/P_3$, ~1.6M random instances, road sweeps) used graphs
   too small or wiring too random to assemble the 10-token composed relay cycles.
   Guided synthesis from $\Delta$-witnesses finds them in seconds.
2. The 66 H-carriers all fall to *unary-trap pairs* (each orientation individually
   infeasible) — closure/unit-propagation still decides these instances correctly. The
   next-session question is whether ternary traps (the 2-SAT killers) compose on the
   H-carriers → NP-hardness inside the $n\le12$ exemplar family, or whether
   closure+2-SAT is exact below some road-profile threshold.
3. The poly-side program is now: greedy class ∪ (S) ∪ (the 76 no-H exemplars +
   multi-spine/$M\ge2$ cases, pending analysis) — with the burden of proof shifted:
   any poly conjecture must first survive `exp27`-style guided synthesis.

## Next steps

1. Extend the synthesizer: multi-pair obstructions (binary traps) on the 76; the
   multi-spine/$M\ge2$ exemplars (105 skipped).
2. Ternary-trap composability on the H-carriers (NP-hardness inside $n\le12$?).
3. Prove the positive direction for the 76: no partner-path pair-shapes ⟹ every
   conditional cycle impossible ⟹ BG-complete (the catalogue lemma, now with the
   correct condition).
