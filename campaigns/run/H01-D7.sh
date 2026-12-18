#!/usr/bin/env bash
# Campaign H01-D7 (exploratory): late event after withdrawal, stale event after reactivation at a new revision
# Usage: campaigns/run/H01.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H01-D7/<run>/resultats.md
CAMPAIGN="H01-D7"; KIND="h01"; DEFAULT_ARMS="naive guard lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../h01/h01_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { H01_SCENARIO=receipt python3 -I -B "$CAMPAIGNS/h01/h01_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }
run_plan late stale
finish
