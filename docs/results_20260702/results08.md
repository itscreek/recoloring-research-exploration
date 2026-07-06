# results08 — The saddle/corridor dichotomy: trap machinery self-blocks at $M=0$; the poly-side conjecture re-scoped to saddle-spined multitrees

*Session 2026-07-07. Scratch `saddle_variant.py` (to be archived as
`experiments/exp21_saddle_traps.py`).*

## Objective

Does the NP-hardness construction (results06/07) extend to saddle spines ($M=0$)?

## Findings (machine-verified on the 17-colour saddle analogue $R^*_0$ of $R^*$)

1. **Saddle gadgets exist syntactically**: free pairs (block $\{c\}$, hop
   $\mathrm{Dep}(\mathrm{ldr})\to A(\mathrm{flw})$), halves (now
   $\mathrm{Dep}(\mathrm{src})\leadsto\mathrm{Dep}(\mathrm{dst})$ — for $M=0$ the
   x-handoff arc $(src@S_0)\to(f@c)$ has source $\mathrm{Dep}(\mathrm{src})$, not
   $T(\mathrm{src})$, since $T$ does not exist). A single ternary trap works: exactly its
   combo blocked, instance Yes (18 tokens).

2. **But polarity-mixed trap systems self-block**: the saddle-H (both unary traps,
   10 tokens) and the all-8 system (102 tokens) are No — **with $\Pi_{bg}$ CYCLIC**:
   saddle halves end and start at the *same* event type $\mathrm{Dep}(t)$, so a half
   ending at $\mathrm{Dep}(t)$ chains directly into a half starting at
   $\mathrm{Dep}(t)$, closing forced cycles that the bg-check *sees*. The bg-check
   answers these correctly; no BG-counterexample arises.

3. **Why $M=1$ is different (the exact mechanism of hardness)**: with a corridor of
   length 1, halves run $T(\mathrm{src})\leadsto\mathrm{Dep}(\mathrm{dst})$ and can only
   be chained through a pair's free hop $\mathrm{Dep}(\mathrm{ldr})\to T(\mathrm{flw})$ —
   the one-way chain $T\to\mathrm{Dep}$ inside each token makes trap cycles
   **orientation-conditional** and invisible to $\Pi_{bg}$. The hardness resource is
   precisely the $T/\mathrm{Dep}$ event separation provided by $M\ge1$, together with
   road depth ($\ge 4$-deep exit roads + first-cell side-entrances + a $\ge3$-deep relay
   entry road with a depth-0 side split).

## Consequences — the refined frontier

- **$M=1$**: NP-hard once $R$ hosts the gadgets (results07). Below the hosting
  threshold (e.g. all satisfies-none $n\le12$ exemplars, incl. others_9): open.
- **$M=0$ (saddle-spined multitrees, every spine a saddle)**: the known hardness
  machinery is structurally blocked. Together with:
    - L1-saddle **[proved, session 6]** (every Dep-minimal pick is safe),
    - the >1.6M-instance session-6 verification (exhaustive $C_4$/$P_3$ on saddle
      exemplars others_1/5, all clean),
    - this session's exp13 saddle sweeps (all L2 residual checks clean),
  the correctly-scoped surviving conjecture is:

> **Saddle-BG conjecture.** For multitrees whose every spine is a saddle:
> Yes $\iff$ (PR) $\wedge$ no dead edge $\wedge$ $\Pi_{bg}$ acyclic.
> Equivalently (given proved L1-saddle): peeling preserves the invariants
> (**L2-saddle**). This would give the first certified beyond-greedy poly class,
> covering 6 of the 9 satisfies-none $n=11$ polytrees (others_1,2,5–8).

- The old "parking dichotomy" (corridor internal cells) is replaced by:
  **$M=0$ vs $M\ge1$-with-hosting-structure** as the conjectured poly/NP-hard axis,
  with a residual open band ($M\ge1$, non-hosting roads).

## Next steps

1. Prove **L2-saddle**: peeling a safe Dep-minimal pick preserves bg-acyclicity for
   saddle-spined $R$. Attack with the in-closure/arc-catalogue formalism: saddle
   webs are road-local (S4), parked arcs are $\mathrm{Dep}(s)\to A(t)$, and the
   residual-cycle alternation should force a pre-peel bg-cycle. The self-blocking
   observation (halves compose in $\Pi_{bg}$) is the conceptual reason it should work.
2. Sharpen the $M=1$ hosting threshold (minimal road profile for a half; is
   others_9 provably non-hosting, and is it poly?).
3. Archive the saddle scripts as exp21; add saddle-H to the regression suite.
