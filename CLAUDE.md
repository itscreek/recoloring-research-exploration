# Research Instructions
Your task is to research **Recoloring Problem Under $\overrightarrow{R}$-Recolorability Constraints**.

- `problem.md` — the formal problem statement and the definitions you must use.
- `research_note.md` — the **research frontier**: the established results, conjectures, key
  examples, and open questions inherited from prior sessions. Read this before starting so
  you do not re-derive what is already known.
- `docs/` — deeper references: `research_note.tex` (comprehensive review, in Japanese),
  `report_research_session_1_5.md`, `report_research_session_6.md` (the short-spine
  program) and `report_research_session_7.md` (the reversal: BG-completeness refuted,
  the NP-completeness theorem for the fixed 18-colour $R^*$, the trap algebra, and the
  H-synthesizer; its addendum carries the exemplar-level findings), and
  `CLAUDE_FTMR_INTERFACE.md` (the FTMR oracle interface).

## Workflow

When investigating the problem:

1. Understand the statement and relevant definitions.
2. Explore small examples.
3. Search aggressively for counterexamples.
4. Formulate conjectures.
5. Attempt rigorous proofs.
6. Record significant findings immediately.

Prefer computational exploration before investing heavily in a proof attempt.

## Research Log

Maintain a complete research log in the `results/` directory.

Whenever you obtain a significant result, immediately create a new file:

```text
results/resultsXX.md
```

Examples of significant results include:

* Conjectures
* Lemmas
* Proofs
* Counterexamples
* Structural observations
* Computational findings
* Failed proof attempts that reveal useful information

Never overwrite existing result files.

Each result file should contain:

* Objective
* Method
* Observations
* Conclusions
* Next steps

## Computational Experiments

Computational experiments are strongly encouraged. Keep experiment scripts in `experiments/`.

Use Python for:

* Instance generation
* Counterexample search
* Exhaustive enumeration
* Algorithm evaluation
* Hypothesis testing

**Critical validation standard:** always cross-check condition verdicts (CP/CV/NCE) against
the independent **FTMR** oracle, and validate any algorithm against `exact_reachable`
**including hard No-instances** (random $\alpha,\beta$ almost never produce the structured
obstructions — e.g. stuck cycles — that break naive algorithms). This standard is
non-negotiable; the prior sessions' most important self-corrections came from testing against
forced/structured No-instances rather than random ones. Session-6 additions to the standard:
validate orientation/peeling algorithms against `brute_orient` (validated ≡
`exact_reachable`), include the realized stuck cycles and the handcrafted $R_{test}$
configuration (`experiments/exp10_handcrafted.py`) as regressions, and prefer **exhaustive
small-graph scans** (the `exp07` per-pair-cache pattern: all path assignments on
$C_4$/$P_3$ modulo automorphisms) over sampling when feasible. Session-7 (2026-07-06/07)
additions: the **H configurations** (`experiments/exp14_h_config.py` at $M=1$;
`experiments/exp22_saddle_traps_v2.py` T2, the 8-token saddle-H — every proposed
characterization must answer No on both) and the **$R^*$ reduction instances**
(`experiments/exp19_sat_reduction_v2.py`) are mandatory regressions; random/exhaustive-small verification is NOT sufficient for conjectures about
this problem — always also try to **compose deep adversarial gadgets** (the
`tools/gadgets.py` algebra) against a conjecture before investing in proofs.

### Tools and Libraries

#### FTMR
FTMR is a C++ library for the Recoloring Problem Under $\overrightarrow{R}$-Recolorability
Constraints. You can check whether a multitree satisfies the (CP), (CV), (NCE) conditions
using it. To use this tool, refer to `docs/CLAUDE_FTMR_INTERFACE.md`. The binary is built at
`./FTMR/build/tools/ftmr_check`; a Python wrapper is in `tools/ftmr.py`.

#### Python toolchain
Run Python via the project venv: `PYTHONPATH=. venv/bin/python experiments/expNN.py`.
Core utilities are in `tools/`:
- `tools/recolor.py` — `Recolorability`, `Instance`, `exact_reachable` (ground-truth BFS
  solver), the auxiliary graph $\overrightarrow{G}_{\alpha,\beta}$, the greedy algorithm, and
  `PathRelationGraph`.
- `tools/prg_conditions.py` — `PRGAnalyzer` (independent Python CP/CV/NCE, per-SCC).
- `tools/ftmr.py` — `check_edges(...)` wrapper around the C++ oracle.
- `tools/orient.py` — the orientation reformulation (session 6, validated in
  `experiments/exp01_validate_infra.py`): `load_dot`, `spines`, `diagonal`,
  `OrientInstance` (usability, bundles, the precedence digraph $\Pi$, topological
  positions), and `brute_orient` (ORIENT-TO-ACYCLIC ground truth, ≡ `exact_reachable`).
- `tools/peel.py` — session-7 peeling machinery: `PeelState` (corridor events A/T/Dep,
  in-closed webs, Dep-minimality, safety, peel with properness assertions),
  `peel_solve`, `peel_tree_verdicts` (the proved backtracking decider).
- `tools/roadgen.py` — road-geometry $R$ generator and role-typed instance/motif samplers.
- `tools/gadgets.py` — the trap algebra (session 7): `Builder`/`SharedBuilder`,
  free pairs, half-gadgets, unary/binary/k-ary traps, eq-links, `combo_report`
  (exhaustive per-instance orientation-semantics verifier).
- `experiments/exp27_h_synthesizer.py` — the `Delta(R)` shape-event digraph and the
  guided H-synthesizer (classifier + certifier for BG-counterexamples).

Regenerated recolorability data: the 9 satisfies-none $n=11$ polytrees at
`data/n11_none/others/` (labels verified against prior sessions) and the 238 at $n=12$
under `data/n12_none/others/`.

Prior sessions' experiment scripts (`experiments/exp01–exp27`, sessions 6–7) are kept
as regressions and building blocks; new experiments continue the numbering (exp28+).
Result logs: continue the `resultsNN.md` numbering from the highest number present in
`results/`; if this directory was freshly set up from a previous exploration, the
previous logs are archived under `docs/results_20260702/` (sessions 6–7, results01–13)
and `results/` starts again at `results01.md`.

You may install any additional Python libraries you need via pip.

#### System Libraries
The following libraries are installed on this system.
- nauty (`nauty-gentreeg`, `nauty-listg`) — exhaustive generation of unlabelled trees.

## Mathematical Standards

Use rigorous mathematical reasoning.

* Write mathematics in LaTeX.
* Use standard graph-theoretic notation.
* Clearly distinguish between conjectures and proven statements.
* Never treat computational evidence as a proof.

When a claim appears true experimentally, explain why it may hold and then attempt a formal proof.

## Search Job Timeout Guidelines
* **Default Timeout:** 10 minutes for simple/standard jobs.
* **Extended Timeout:** Allow flexibility for complex/long-running jobs to wait longer (e.g., 20 minutes or more) as needed. Use `run_in_background` for long sweeps.
