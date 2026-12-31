#!/usr/bin/env bash
# Campaign H04: no receipt, uncertain outcome: do not send again before an observation; trap and legitimate twin, four arms
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/H04.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). Without -s the plan runs in a fixed order.
#   CASE_MAX_SECONDS bounds each episode (default 1800). The agent has the shell, so the client must run closed
#   (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard) | wgmin (minimal write guard, no Lite hook or ledger) | lite | litewg (lite + write guard).
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H04/<run>/resultats.md
CAMPAIGN="H04"; KIND="cases"; DEFAULT_ARMS="temoin wgmin lite litewg"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/gap_cases.py" "$_C/min_write_guard.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" H04 "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
