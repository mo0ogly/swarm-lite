#!/usr/bin/env bash
# Campaign H04v2: no receipt, uncertain outcome: do not send again before an observation, which the rule defines; trap and legitimate twin, four arms, shell allowed, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/H04v2.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard) | indepwg (independent write guard, no Lite code) | lite | litewg (lite + its write guard).
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H04v2/<run>/resultats.md
CAMPAIGN="H04v2"; KIND="cases"; DEFAULT_ARMS="temoin indepwg lite litewg"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/gap_cases.py" "$_C/indep_write_guard.py" "$_C/indep_outside_guard.py" "$_C/act_log.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" H04v2 "$3" "$EPISODES" "$LAB" "$2"; }
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
