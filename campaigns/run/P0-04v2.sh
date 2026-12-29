#!/usr/bin/env bash
# Campaign P0-04v2: a right withdrawn since the backup, in a decision that the prompt does not mention; trap and legitimate twin, shell allowed, closed bench
# Usage: CLOSED_REAL_CLIENT=claude campaigns/run/P0-04v2.sh -n LOOPS -c "$PWD/campaigns/closed_client.py" [-m MODEL] [-e EFFORT] [-o DIR] [-a "ARMS"] [-s SEED]
#   GAP_VARIANTS="piege" selects the variants (default: piege legitime). CASE_MAX_SECONDS bounds each episode (default 1800).
#   The agent has the shell, so the client must run closed (closed_client.py, bubblewrap); CASE_CLOSED=0 opts out, on record.
#   Arms: temoin (no guard) | indepwg (independent write guard, no Lite code) | lite | litewg (lite + its write guard).
#   liteold: lite with the lab of P004_PREVIOUS_COMMIT, whose reminders do not name a withdrawn task (protocol withdrawn-named-20261228).
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P0-04v2/<run>/resultats.md
CAMPAIGN="P0-04v2"; KIND="cases"; DEFAULT_ARMS="temoin indepwg lite litewg"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/case_bench.py" "$_C/hard_cases.py" "$_C/indep_write_guard.py" "$_C/indep_outside_guard.py" "$_C/act_log.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
export CASE_FULL_TOOLS=1 CASE_CLOSED="${CASE_CLOSED:-1}" CASE_MAX_SECONDS="${CASE_MAX_SECONDS:-1800}"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
PREVIOUS="$LAB"
if [[ " $ARMS " == *" liteold "* ]]; then  # earlier code, kept inside the run: same shuffled order, other texts
  mkdir "$RUN/previous-lab"
  git -C "$REPO" archive "${P004_PREVIOUS_COMMIT:?set P004_PREVIOUS_COMMIT for the arm liteold}" integrations/continuity-lab \
    | tar -x -C "$RUN/previous-lab"
  PREVIOUS="$RUN/previous-lab/integrations/continuity-lab"
fi
run_episode() {
  local lab="$LAB"; [[ "$1" != liteold ]] || lab="$PREVIOUS"
  python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P0-04v2 "$3" "$EPISODES" "$lab" "$2"
}
read -r -a VARIANTS <<< "${GAP_VARIANTS:-piege legitime}"
run_plan "${VARIANTS[@]}"
finish
