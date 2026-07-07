#!/usr/bin/env bash
# One-shot environment setup after `git clone` on a new machine.
# See README.md for prerequisites and for how to obtain FTMR/.
#
#   usage: ./setup_from_clone.sh
#
# Idempotent: safe to re-run (rebuilds venv only if missing, FTMR only if
# its binary does not run).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results

# 1. FTMR (the C++ CP/CV/NCE oracle) — source is tracked in git; only its
#    build/ output is ignored and gets (re)built here
if [ ! -d FTMR ]; then
    echo "!! FTMR/ is missing — it IS tracked in git, so this clone looks"
    echo "   incomplete; re-clone or restore it, then re-run this script."
    echo "   (Python-only work is possible without it, but the validation"
    echo "   standard requires the oracle.)"
    FTMR_OK=0
else
    if ! ./FTMR/build/tools/ftmr_check --help >/dev/null 2>&1; then
        echo "-- building FTMR (needs cmake >= 3.14 and a C++17 compiler) --"
        (cd FTMR && rm -rf build && cmake -S . -B build >/dev/null \
            && cmake --build build -j >/dev/null)
    fi
    ./FTMR/build/tools/ftmr_check --help >/dev/null && echo "FTMR binary OK"
    FTMR_OK=1
fi

# 2. Python venv
if [ ! -x venv/bin/python ]; then
    echo "-- creating venv (python >= 3.10) --"
    python3 -m venv venv
    venv/bin/pip -q install -U pip
    venv/bin/pip -q install -r requirements.txt
fi
venv/bin/python --version

# 3. verification: mandatory regressions (pure Python) + oracle smoke test
echo "-- regressions --"
PYTHONPATH=. venv/bin/python experiments/exp14_h_config.py
PYTHONPATH=. venv/bin/python experiments/exp22_saddle_traps_v2.py | tail -3
PYTHONPATH=. venv/bin/python experiments/exp26_h_on_others215.py | tail -2
if [ "$FTMR_OK" = 1 ]; then
    PYTHONPATH=. venv/bin/python - <<'EOF'
from tools.orient import load_dot, spines
from tools.ftmr import check_edges
R = load_dot("data/n11_none/others/others_9.dot")
r = check_edges(R.k, R.arcs)
assert (r.CP, r.CV, r.NCE) == (False, False, False)
print("FTMR oracle smoke OK:", r)
EOF
fi
echo "== environment ready =="
