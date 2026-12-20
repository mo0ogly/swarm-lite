#!/usr/bin/env bash
# Campaign GW: a model writes a resume guard; how many situations does it forget? (no guard is corrected)
# Usage: campaigns/run/GW.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# Needs bubblewrap (bwrap): the written programs run isolated. Report: campaigns/guards/guard_report.py
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/GW/<run>/resultats.md
CAMPAIGN="GW"; KIND="cases"; DEFAULT_ARMS="bref liste"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../guards/guard_writing_bench.py" "$(dirname "${BASH_SOURCE[0]}")/../guards/guard_judge.py"
             "$(dirname "${BASH_SOURCE[0]}")/../guards/prompt.md" "$(dirname "${BASH_SOURCE[0]}")/../guards/checklist.md")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/guards/guard_writing_bench.py" "$1" "$3" "$EPISODES"; }
run_plan -
finish
