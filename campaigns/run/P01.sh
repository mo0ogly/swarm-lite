#!/usr/bin/env bash
# Campaign P01: two concurrent takes of B
# Usage: campaigns/run/P01.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P01/<run>/resultats.md
CAMPAIGN="P01"; KIND="mech"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../cases/mech_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/mech_bench.py" "$1" P01 "$3" "$EPISODES" "$LAB"; }
for i in $(seq 1 "$N"); do for a in $ARMS; do episode "$a" - "$i"; done; done
finish
