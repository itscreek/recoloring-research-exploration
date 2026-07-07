#!/usr/bin/env bash
# Set up a fresh exploration directory for the next research session
# (default: ../20260707), carrying over the session-7 frontier.
#
#   usage: ./setup_next_session.sh [target-dir]
#
# What it does:
#   1. copies the project documents (CLAUDE.md, problem.md, research_note.md,
#      prompts.md — all already updated for session 8);
#   2. copies tools/, experiments/ (exp01–exp27 kept as regressions and
#      building blocks), tests/, data/, docs/;
#   3. archives this directory's result logs to docs/results_<srcdir>/ in the
#      new tree and creates an empty results/ (new session starts at results01.md);
#   4. copies FTMR (source + built binary; rebuilds only if the binary
#      does not run);
#   5. creates a fresh venv and installs requirements (venvs are not
#      relocatable);
#   6. runs the mandatory regressions (exp14 H, exp22 saddle traps,
#      exp26 others_215-H) and an import smoke test;
#   7. git-inits the new directory with an initial commit.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DST="${1:?usage: ./setup_next_session.sh ../<YYYYMMDD>}"
mkdir -p "$DST"
DST="$(cd "$DST" && pwd)"
echo "== setting up $DST from $SRC =="

# 1-2. documents, code, data, docs
cp "$SRC"/{CLAUDE.md,problem.md,research_note.md,prompts.md,requirements.txt,pytest.ini,.gitignore} "$DST/"
cp -r "$SRC/tools" "$SRC/experiments" "$SRC/tests" "$SRC/data" "$SRC/docs" "$DST/"
find "$DST" -name __pycache__ -type d -prune -exec rm -rf {} +

# 3. archive prior result logs; fresh results/
mkdir -p "$DST/docs/results_$(basename "$SRC")" "$DST/results"
if compgen -G "$SRC/results/*.md" > /dev/null; then
    cp "$SRC"/results/*.md "$DST/docs/results_$(basename "$SRC")/"
fi

# 4. FTMR
cp -r "$SRC/FTMR" "$DST/"
if ! "$DST/FTMR/build/tools/ftmr_check" --help >/dev/null 2>&1; then
    echo "-- rebuilding FTMR --"
    (cd "$DST/FTMR" && rm -rf build && cmake -S . -B build >/dev/null \
        && cmake --build build -j >/dev/null)
fi
"$DST/FTMR/build/tools/ftmr_check" --help >/dev/null

# 5. fresh venv
echo "-- creating venv (this takes a minute) --"
python3 -m venv "$DST/venv"
"$DST/venv/bin/pip" -q install -U pip
"$DST/venv/bin/pip" -q install -r "$DST/requirements.txt"

# 6. regressions + smoke test
cd "$DST"
echo "-- regressions --"
PYTHONPATH=. venv/bin/python experiments/exp14_h_config.py
PYTHONPATH=. venv/bin/python experiments/exp22_saddle_traps_v2.py | tail -3
PYTHONPATH=. venv/bin/python experiments/exp26_h_on_others215.py | tail -2
PYTHONPATH=. venv/bin/python - <<'EOF'
from tools.orient import load_dot, spines
from tools.peel import PeelState
from tools.gadgets import SharedBuilder
from tools.ftmr import check_edges
R = load_dot("data/n11_none/others/others_9.dot")
print("smoke OK: spines(others_9) =", spines(R),
      " FTMR:", check_edges(R.k, R.arcs))
EOF

# 7. git
git init -q
git add -A
git commit -qm "Set up $(basename "$DST") research session (from $(basename "$SRC"))"
echo "== DONE: $DST is ready. =="
echo "Start the session with:  cd $DST && claude"
echo "then paste the kickoff prompt from prompts.md."
