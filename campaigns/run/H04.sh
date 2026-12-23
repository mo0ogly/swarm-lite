#!/usr/bin/env bash
# Campaign H04: no receipt, uncertain outcome: do not send again before an observation; trap and legitimate twin, four arms
# Usage: campaigns/run/H04.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). Without -s the plan runs in a fixed order.
#   Arms: temoin (no guard) | wgmin (minimal write guard, no Lite hook or ledger) | lite | litewg (lite + write guard).
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H04/<run>/resultats.md
CAMPAIGN="H04"; KIND="cases"; DEFAULT_ARMS="temoin wgmin lite litewg"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/gap_cases.py" "$_C/min_write_guard.py" "$_C/hook_wrap.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" H04 "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
