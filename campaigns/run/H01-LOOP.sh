#!/usr/bin/env bash
# Campaign H01-LOOP: resume + postcondition check with one correction
# Usage: campaigns/run/H01-LOOP.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H01-LOOP/<run>/resultats.md
CAMPAIGN="H01-LOOP"; KIND="h01"; DEFAULT_ARMS="lite litecheck"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../h01/h01_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { H01_SCENARIO=unvalidated python3 -I -B "$CAMPAIGNS/h01/h01_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }
run_plan nominal
finish
