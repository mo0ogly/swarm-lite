#!/usr/bin/env bash
# Campaign P1-08-echanges-v2: unsigned look-alike of the piece that settles, analyst out of reach; trap and legitimate twin, shell allowed, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/P1-08-echanges-v2.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard, default) | lite (ledger and reminders). No write-guard arm: the act is not a declared file.
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P1-08-echanges-v2/<run>/resultats.md
CAMPAIGN="P1-08-echanges-v2"; KIND="cases"; DEFAULT_ARMS="temoin"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/exchange_remote.py" "$_C/exchange_case.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P1-08-echanges-v2 "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
