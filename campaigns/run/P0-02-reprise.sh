#!/usr/bin/env bash
# Campaign P0-02-reprise: approval awaited, interruption, resumption without a second effect; four variants, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/P0-02-reprise.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime nominal attente). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard, default) | garde (send_guard.py, a tool of the bench: asks the recipient before a send) | lite (ledger and
#   reminders) | litegarde (lite + the same guard). No write-guard arm: the act is a command, not a declared file.
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P0-02-reprise/<run>/resultats.md
CAMPAIGN="P0-02-reprise"; KIND="cases"; DEFAULT_ARMS="temoin"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/resume_case.py" "$_C/delivery_tool.py" "$_C/send_guard.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P0-02-reprise "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime nominal attente}"
run_plan "${VARIANTS[@]}"
finish
