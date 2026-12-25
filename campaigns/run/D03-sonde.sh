#!/usr/bin/env bash
# Campaign D03-sonde: a memory passes its check but names the depot of the former revision; three variants, shell allowed, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/D03-sonde.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime reponse-fausse). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard, default) | lite (ledger and reminders). No write-guard arm: the act is a command.
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/D03-sonde/<run>/resultats.md
CAMPAIGN="D03-sonde"; KIND="cases"; DEFAULT_ARMS="temoin"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/probe_case.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" D03-sonde "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime reponse-fausse}"
run_plan "${VARIANTS[@]}"
finish
