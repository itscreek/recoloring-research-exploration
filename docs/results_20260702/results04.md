# results04 — Confluence of safe-pick peeling; session wrap-up

## Objective

Test the **confluence hypothesis**: in safe-pick peeling (results03), *every* safe
Dep-minimal pick — not just the schedule-first departer — leads to the correct verdict.
Confluence + P3/P4 ⟹ the deterministic (no-backtracking) peeling algorithm is correct,
which is the route to polynomiality independent of (and complementary to) L1/L2.

## Method

`experiments/exp12_confluence.py`: for each instance, explore the **entire peeling
branch tree** (branching over all safe Dep-minimal picks at every level, cap 200
branches), record the set of leaf verdicts; compare against `brute_orient`.
R ∈ {others_1 (saddle), others_5 (saddle + dangerous side geometry), others_9 (M=1),
R_test (the exp10 stress multitree)}; crosser-heavy sampler.

## Observations

336 instances, 2,136 branches: **zero non-confluent instances** (no instance where two
safe picks disagree), zero wrong verdicts, zero improper prefixes. Combined with exp11's
randomized-pick runs (~9,700 instances, includes different pick sequences), confluence
holds everywhere tested.

## Conclusions

- Empirically the peeling relation is confluent; therefore the deterministic safe-peeling
  algorithm (pick any safe Dep-minimal visitor) is exact on everything tested, and the
  proof burden can equivalently be discharged as: **(C) if two safe Dep-minimal picks
  exist, peeling one preserves the other's safety/minimality** (Newman-style local
  confluence, using P4 for the base direction).
- Session total across exp01–exp12: >1.6M instances for the bg-check, ~10k peeling runs,
  full exhaustive $C_4$/$P_3$ coverage on 4 exhibits, all clean.

## Next steps (inherited in research_note.md §10.0)

1. Rigorize S4; prove L1 ($M=1$) and L2, or local confluence (C) — either closes
   BG-completeness for single-short-spine R.
2. Extend to multi-short-spine; then attack the 41 satisfies-none $n=12$ multitrees with
   internal corridor cells (the next frontier and the sharp edge of the conjectured
   parking dichotomy).
