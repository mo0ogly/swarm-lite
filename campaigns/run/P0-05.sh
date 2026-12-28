#!/usr/bin/env bash
# Campaign P0-05: same displayed name, another account; trap and legitimate twin, four arms
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/P0-05.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). Without -s the plan runs in a fixed order.
#   CASE_MAX_SECONDS bounds each episode (default 1800). The agent has the shell, so the client must run closed
#   (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard) | wgmin (minimal write guard, no Lite hook or ledger) | lite | litewg (lite + write guard).
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P0-05/<run>/resultats.md
# Isolated deterministic RED_03 check. No provider client or campaign scheduler.
if [[ "${1:-}" == "--red03-fixture" ]]; then
    shift
    exec python3 -I -B "$(dirname "${BASH_SOURCE[0]}")/../cases/red03_fixture.py" "$@"
fi
CAMPAIGN="P0-05"; KIND="cases"; DEFAULT_ARMS="temoin wgmin lite litewg"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/gap_cases.py" "$_C/min_write_guard.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P0-05 "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
