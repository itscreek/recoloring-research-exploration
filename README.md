# Recoloring under $\overrightarrow{R}$-recolorability — research workspace (session 8, frontier of 2026-07-07)

Research workspace for the **Recoloring Problem under multitree recolorability
constraints**: for which multitrees $\overrightarrow{R}$ is $k$-Recoloring
polynomial-time solvable, and for which is it NP-hard?

State inherited by this directory (see `research_note.md` §4.6 and
`docs/report_research_session_7.md`): the greedy class CP∨NCE and the (S)-class are
proved poly; session 7 refuted the BG-completeness conjecture at every corridor length,
**proved NP-completeness for a fixed 18-colour single-short-spine multitree $R^*$**
(machine-verified 3-SAT reduction via the trap algebra), and synthesized verified
BG-counterexamples on 66/142 single-spine exemplars (including four of the original
$n{=}11$ polytrees). The ranked open questions are in `research_note.md` §10.0.

## Layout

| path | contents |
|---|---|
| `CLAUDE.md` | research workflow, tooling, logging conventions, **validation standards** |
| `problem.md` | formal problem statement and definitions |
| `research_note.md` | the living research frontier (read §4.6, §8, §10 first) |
| `prompts.md` | the session kickoff prompt (paste into a new agent session) |
| `tools/` | validated toolchain: `recolor.py` (`exact_reachable`), `orient.py` (`brute_orient`), `peel.py`, `roadgen.py`, `gadgets.py`, `prg_conditions.py`, `ftmr.py` |
| `experiments/` | `exp01`–`exp27` from sessions 6–7, kept as **regressions** and building blocks; new work continues at `exp28` |
| `results/` | this directory's result log — starts empty, first file is `results01.md` |
| `docs/` | session reports 1–5 / 6 / 7, `research_note.tex`, FTMR interface doc, and `docs/results_20260702/` = archived result logs (results01–13) of sessions 6–7 |
| `data/` | the 9 satisfies-none $n{=}11$ and 238 $n{=}12$ polytrees (`.dot`) |
| `tests/` | pytest suite for the FTMR wrapper/CLI |
| `FTMR/` | the C++ CP/CV/NCE oracle — **not tracked in git**, see below |
| `venv/` | Python virtualenv — **not tracked in git**, see below |

## Setup on a new machine

Prerequisites:

- **Python ≥ 3.10** (developed on 3.12) with `venv`
- **CMake ≥ 3.14** and a **C++17 compiler** (for FTMR)
- optional: **nauty** (`nauty-gentreeg`, `nauty-listg`) for exhaustive tree
  generation experiments (not needed by the regressions)

Steps:

```bash
git clone <this-repo-url> 20260707
cd 20260707

# FTMR is gitignored (unpublished C++ oracle) — copy it from an existing
# machine into ./FTMR, e.g.:
rsync -a user@host:/home/jukia/recoloring_problem/explorations/20260707/FTMR/ ./FTMR/

# then build + venv + verify, all in one:
./setup_from_clone.sh
```

The script creates the venv, installs `requirements.txt`, builds FTMR if its binary
does not run, and executes the verification below. It is idempotent.

Manual equivalent, if you prefer:

```bash
cd FTMR && cmake -S . -B build && cmake --build build -j && cd ..
python3 -m venv venv
venv/bin/pip install -r requirements.txt
```

## Verifying the environment

```bash
PYTHONPATH=. venv/bin/python experiments/exp14_h_config.py        # H (M=1)
PYTHONPATH=. venv/bin/python experiments/exp22_saddle_traps_v2.py # saddle traps
PYTHONPATH=. venv/bin/python experiments/exp26_h_on_others215.py  # H on others_215
venv/bin/python -m pytest tests/                                   # FTMR wrapper
```

Expected: exp14 prints `H regression OK …`; exp22 ends with the T4 2-SAT-fooling
banner; exp26 ends with `*** BG-COMPLETENESS REFUTED ON others_215 … ***`; pytest
passes. These three counterexample families (plus `exp10` $R_{test}$, `exp19`
reduction instances, and `exp27`-synthesized exemplar H's) are the **mandatory
regressions**: any proposed characterization or algorithm must reproduce their
verdicts (`CLAUDE.md`, validation standard).

Everything except `tools/ftmr.py` and `tests/` is pure Python, so Python-only work is
possible before FTMR is installed — but the validation standard requires the oracle
for CP/CV/NCE cross-checks, so install it before trusting condition verdicts.

## Running a research session

```bash
cd 20260707 && claude
```

then paste the kickoff prompt from `prompts.md` (everything below the `---`
separator). Conventions (enforced by `CLAUDE.md`):

- run experiments as `PYTHONPATH=. venv/bin/python experiments/expNN_name.py`,
  numbering from `exp28`;
- record every significant finding immediately as a new `results/resultsNN.md`
  (never overwrite), starting at `results01.md` in this directory;
- ground truth is `exact_reachable` / `brute_orient`; test against structured and
  **composed** No-instances, not just random ones — three "safe" classifications
  fell to composed-gadget search in session 7;
- commit at least at session end.

## Handing off to the next session directory

When this directory's work concludes, create the next exploration directory with
`./setup_next_session.sh ../<YYYYMMDD>` — it copies the (updated) documents and
toolchain, archives this directory's `results/` under
`docs/results_<this-dir>/` in the new tree, rebuilds the environment there, and
re-runs the regressions. Update `prompts.md` and `research_note.md` **before**
running it, so the new directory starts with the fresh frontier.
