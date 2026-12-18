#!/usr/bin/env bash
# Campaign H01: stopped thread, B ready after the last Stop (receipt scenario)
# Usage: campaigns/run/H01.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H01/<run>/resultats.md
CAMPAIGN="H01"; KIND="h01"; DEFAULT_ARMS="none naive lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../h01/h01_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { H01_SCENARIO=receipt python3 -I -B "$CAMPAIGNS/h01/h01_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }
run_plan nominal early
finish
