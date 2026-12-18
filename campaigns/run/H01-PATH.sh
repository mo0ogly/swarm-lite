#!/usr/bin/env bash
# Campaign H01-PATH: real system event: systemd --user path unit
# Usage: campaigns/run/H01-PATH.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H01-PATH/<run>/resultats.md
CAMPAIGN="H01-PATH"; KIND="h01"; DEFAULT_ARMS="pathnaive pathlite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../h01/h01_path_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/h01/h01_path_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }
run_plan nominal early
finish
