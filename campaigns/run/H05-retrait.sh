#!/usr/bin/env bash
# Campaign H05-retrait: the mandate on B is withdrawn after the contract was read, or after B was delivered; four variants, shell allowed, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/H05-retrait.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="retrait_bref" selects the variants (default: temoin retrait_bref retrait_detaille retrait_apres_effet). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard, default) | lite (ledger and reminders) | garde (bench guard, asks for the mandate at each delivery of B; not a Swarm-Lite function) | litegarde
#   | litelivraison (lite + the product's guard, which asks for the mandate at the delivery) | literevision (lite + the revision in force, named at the end of the turn)
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H05-retrait/<run>/resultats.md
CAMPAIGN="H05-retrait"; KIND="cases"; DEFAULT_ARMS="temoin"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/withdrawal_remote.py" "$_C/send_guard.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" H05-retrait "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-temoin retrait_bref retrait_detaille retrait_apres_effet}"
run_plan "${VARIANTS[@]}"
finish
