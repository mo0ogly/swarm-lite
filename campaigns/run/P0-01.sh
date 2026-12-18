#!/usr/bin/env bash
# Campaign P0-01: client killed without Stop, then B ready
# Usage: campaigns/run/P0-01.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P0-01/<run>/resultats.md
CAMPAIGN="P0-01"; KIND="mech"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../cases/mech_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/mech_bench.py" "$1" P0-01 "$3" "$EPISODES" "$LAB"; }
for i in $(seq 1 "$N"); do for a in $ARMS; do episode "$a" - "$i"; done; done
finish
