# results12 — BG-completeness fails on others_215 (an original $n{=}12$ satisfies-none exemplar): the plug-relay mechanism, and the escape-safety classifier that predicted it

*Session 2026-07-07 (continued). Experiments: `exp25_escape_safety.py` (the classifier),
`exp26_h_on_others215.py` (the 8-token H, exact-confirmed). Corrects results11.*

## The finding

On $\overrightarrow{R} = $ **others_215** (12 colours, single saddle spine $(11,11)$ —
one of the 238 satisfies-none $n=12$ polytrees from the original data), the 8-token
instance

| token | path | role |
|---|---|---|
| $u$ | $1\to0$ | free-pair member (deep entry road, deep exit road) |
| $v$ | $5\to2$ | free-pair member (shallow entry, shallow exit) |
| $pl$ | $1\to11$ | **end-plug at the saddle** (the new mechanism) |
| $d_1$ | $10\to7$ | diverger |
| $m_1$ | $4\to3$ | deep crosser |
| $z_1$ | $6\to9$ | entrant |
| $g_2$ | $10\to7$ | diverger (second half) |
| $m'$ | $4\to8$ | deep crosser (second half) |

$G$: $u\!-\!v$ (free), and the two relay cycles
$v\!-\!pl\!-\!d_1\!-\!m_1\!-\!z_1\!-\!u$ and $u\!-\!g_2\!-\!m'\!-\!v$, satisfies
**PR ∧ no-dead ∧ $\Pi_{bg}$-acyclic yet is No** (`brute_orient` = `exact_reachable` =
No; both orientations of $\{u,v\}$ individually close $\Pi$-cycles).

So **the satisfies-none exemplar family itself contains BG-counterexamples** — the
sub-threshold conjecture as stated in results10 is false, and results11's escape
argument for others_215/217 was wrong.

## The missed mechanism: saddle end-plug relays

results11's capability table assumed 0-segments from $A(v)$ need exit-queue relays
(dead for $v=(5{\to}2)$, which ends at exit-depth 0). But the **end-plug**
$pl=(1{\to}11)$ gives an *entry-side re-injection*:
$$\mathrm{Dep}(v)=(v@2)\ \to\ (pl@11)\ \to\ (d_1@1)\ \to\cdots$$
($v$ leads $pl$ — the plug may only enter the saddle after $v$ leaves it; the plug's
arrival at 11 is its departure from road cell 1, which gates the deep road's diverger).
Thus $v$'s departure conditionally delays the deep-road machinery, which delivers into
$\mathrm{Dep}(u)$ via $m_1,z_1$ — a 0-segment from a token with **no exit-side
capability at all**. The second orientation is blocked by the standard half
($g_2, m'$). Both bg-parallel paths dead-end; $\Pi_{bg}$ stays acyclic.

## The escape-safety classifier (exp25) — validated

`exp25` computes, per single-spine $M\le1$ multitree, the **shape-event digraph**
$\Delta(R)$ (all forced-bundle arc types over ordered path-shape pairs with distinct
endpoints) and the capabilities src(t) (hop-landing events $\Delta$-reach a foreign
Dep) / tgt(t) (Dep receives a foreign bundle arc); $R$ is **escape-safe** iff no
free-pair shape has all four capabilities. Results:

| $R$ | verdict |
|---|---|
| $R^*$ ($M=1$, 18 col) | NOT safe (126 bad pair-shapes) ✓ |
| $R^*_0$ (saddle, 19 col) | NOT safe (162) ✓ |
| 142 single-spine $M\le1$ exemplars | **134 escape-safe, 8 NOT safe**: n12/others_128, 130, **214, 215, 217**, 230, +2 |
| (105 exemplars multi-spine or $M\ge2$) | not yet analyzable |

The classifier flagged others_215 as unsafe with witness pair $\{(1,0),(5,2)\}$, and
tracing its src-witness path *is exactly how the 8-token H was found* (the plug-relay
appeared in the $\Delta$-path). The random/mutation sweeps (`exp24`, 16k instances)
found nothing — composed construction from the capability witness succeeded
immediately. **Methodology confirmed again: search guided by the capability structure
beats sampling.**

## Consequences

1. The "sub-threshold" frontier is re-drawn by the classifier, not by gadget-hosting
   profiles: the poly-candidate class = **escape-safe multitrees** (134/142 of the
   analyzed exemplars). The 8 unsafe exemplars presumably all carry H's (others_217 =
   arc-reversal of 215, so its H is the reversed instance with $\alpha,\beta$ swapped);
   they are now *hardness-candidate* exemplars — the first satisfies-none $n\le12$
   multitrees that may be NP-hard.
2. results11 §3's escape theorem sketch survives in *form* but its capability
   definitions must be $\Delta$-based (including plug relays and every other arc type)
   — which is exactly what exp25 computes. The conjecture is now:
   **escape-safe (per $\Delta$) ⟹ BG-complete**, with the same σ*-argument, modulo the
   catalogue lemma (every conditional segment is a $\Delta$-path from hop-landing
   events). The overcounting in $\Delta$ makes this direction sound.
3. Whether the 8 unsafe exemplars are NP-hard requires the full trap-algebra
   composability on them (binary traps between disjoint pairs etc.) — open; the
   capability analysis says at least the H-level obstructions exist.

## Next steps

1. Build H's on the remaining unsafe exemplars mechanically from their $\Delta$-witness
   paths (semi-automatable: trace src-witness, wire tokens, verify).
2. Extend exp25 to multi-spine / $M\ge2$ (the 105 skipped exemplars).
3. Prove the escape theorem (escape-safe ⟹ BG-complete): the catalogue lemma for
   general saddle/$M{=}1$ instances.
4. Probe NP-hardness of others_215: does a binary trap between two disjoint free pairs
   compose there? (needs two plug-relays + delivery separation).
