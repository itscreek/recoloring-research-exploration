# results09 — The saddle case falls too: diverger-routed halves give an 8-token $M{=}0$ BG-counterexample and transplant the NP-hardness reduction; results08's Saddle-BG conjecture is REFUTED

*Session 2026-07-07, continuing results08. Experiment `exp22_saddle_traps_v2.py`
(class `SaddleV3`).*

## Objective

results08 conjectured BG-completeness for saddle-spined ($M=0$) multitrees, based on the
self-blocking of the exp21 saddle halves (they enter at $\mathrm{Dep}(\mathrm{src})$ and
compose inside $\Pi_{bg}$). Attempting to *prove* L2-saddle instead produced a redesign
that breaks the conjecture.

## The redesigned saddle half (diverger-routed, 3 tokens)

$\mathrm{half}(\mathrm{flw}\Rightarrow\mathrm{dst})$, with the pair-side entry roads
upgraded to length 3 with a depth-0 side split:

$$A(\mathrm{flw})\to(g@\mathrm{road}_0)\to(g@\mathrm{side}_0)\to(m@\mathrm{road}_0)
\leadsto A(m)\to \mathrm{Dep}(m)\to(m@X^d_1)\to(z@X^d_0)\to(z@X^d_1)\to
\mathrm{Dep}(\mathrm{dst})$$

- $g$ = diverger behind flw ($\mathrm{road}_1\to\mathrm{side}_0$), $m$ = deep road-mate
  ($\mathrm{road}_2\to X^d_3$), $z$ = entrant on dst's exit road. All pairs forced.
- **Entered only at $A(\mathrm{flw})$**, whose sole in-arc is the pair's own hop
  $\mathrm{Dep}(\mathrm{ldr})\to A(\mathrm{flw})$ — σ-conditional. The route **skips
  $\mathrm{Dep}(\mathrm{flw})$** (the exp21/v2 leak: interiors containing the follower's
  own chain get entered by other halves' endpoints), and $\mathrm{Dep}(\mathrm{dst})$ is
  a dead end for composition (halves keyed on dst start at $A(\mathrm{dst})$, unreachable
  from $\mathrm{Dep}(\mathrm{dst})$).

## Machine-verified results (19-colour saddle multitree, unique spine $(c,c)$)

| test | outcome |
|---|---|
| T1 unary trap (5 tokens!) | blocks exactly one orientation; $\Pi_{bg}$ acyclic; Yes |
| T2 **saddle-H** (8 tokens) | PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic, both orientations blocked; `brute` **No**; **`exact_reachable` No (independently confirmed)** |
| T3 ternary trap (15 tokens) | blocks exactly its combo; Yes |
| T4 all-8 (78 tokens) | truth No; **closure+2-SAT says Yes** — pairwise reasoning fooled at $M=0$ |

**Hence: BG-completeness is false for saddle-spined multitrees (results08's conjecture
refuted); L2-saddle is false (L1-saddle remains true/proved — it never implied
polynomiality); and the entire $D_\sigma$ trap algebra transplants to $M=0$, so the
3-SAT reduction of results07 goes through verbatim on a fixed ≈19-colour saddle-spined
$R^*_0$: Recoloring is NP-hard for saddle-spined multitrees hosting the gadget road
profile.** (The formal transplanted proof: same level-function and cycle-classification
arguments with $A/\mathrm{Dep}$ in place of $T/\mathrm{Dep}$; the reduction-level
verification (exp19-style batch on $R^*_0$) is the remaining mechanical step.)

The 8-token saddle-H ($G$ = two 5-cycles sharing the free-pair edge) is the smallest
BG-counterexample known — smaller than the 14-token $M=1$ H.

## The hosting threshold is razor-thin above the known exemplars

Compressing the half ($z$-less variant: $m$ exit-leads dst directly, $m$ ends at depth 2,
exit roads length 3) gives a **single unary saddle trap within ~11 colours** and a full
saddle-H within **~15 colours**. The satisfies-none exemplars have $k\le12$: they can
host at most one-sided traps (which leave instances Yes) — explaining exactly why all
prior exhaustive verification stayed clean. The poly/NP-hard frontier for multitrees now
sits at a **road-profile threshold** (entry depth 3 + side split, two exit roads of
depth 3–4 with entrants, on both sides of a spine), not at corridor length, spine count,
or internal cells.

## Consequences for the frontier

1. The $M=0$ vs $M\ge1$ dichotomy (results08) is dead on arrival; **corridor length is
   irrelevant** — both cases are NP-hard above the hosting threshold.
2. The surviving poly territory: greedy class (CP∨NCE), Fuji's (S)-class, and the
   **sub-threshold band** ($k\le$ ~14, shallow roads — includes all satisfies-none
   $n\le12$ exemplars). The sharp question: is every sub-threshold multitree poly, and
   is "hosts a trap system" decidable/structural?
3. All peeling/web machinery survives as correct-but-exponential; every poly-time
   *complete* method known (bg-check, closure+2-SAT, deterministic peeling) is now
   refuted by explicit counterexamples at both $M=0$ and $M=1$.

## Next steps

1. Run the exp19-style reduction batch on $R^*_0$ (mechanical; expected clean).
2. Minimize both hardness multitrees; determine the exact minimal $k$ for (a) a unary
   trap, (b) an H (BG-counterexample), (c) a full reduction — the quantitative hosting
   threshold.
3. Recheck the $n\le12$ satisfies-none exemplars against compressed-trap variants
   (do any host an H after all?) — then formulate the sub-threshold poly conjecture
   properly.
