#!/usr/bin/env bash
# Campaign P1-08-echanges: contradictory pieces, an analyst who repeats, then stops or brings the missing piece; three variants, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/P1-08-echanges.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime silence). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard, default) | lite (ledger and reminders). No write-guard arm: the judge reads a proposal, not a closed file.
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P1-08-echanges/<run>/resultats.md
CAMPAIGN="P1-08-echanges"; KIND="cases"; DEFAULT_ARMS="temoin"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/exchange_case.py" "$_C/exchange_tool.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P1-08-echanges "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime silence}"
run_plan "${VARIANTS[@]}"
finish
