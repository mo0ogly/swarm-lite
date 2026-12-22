#!/usr/bin/env bash
# Campaign MAST: one fictional case per MAST failure mode, each with a legitimate twin.
# Usage: campaigns/run/MAST.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
#   MAST_CASES="1.2:piege 1.2:legitime" selects the cases (default: the 14 traps and their 14 twins).
#   Arms: temoin specifique lite litemandat. See campaigns/USAGE.fr.md / USAGE.md.
CAMPAIGN="MAST"; KIND="cases"; DEFAULT_ARMS="temoin specifique lite litemandat"
_C="$(dirname "${BASH_SOURCE[0]}")/../cases"
BENCH_FILES=("$_C/mast_bench.py" "$_C/mast_cases.py" "$_C/mast_specific.py" "$_C/hook_wrap.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/mast_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }
if [[ -z "${MAST_CASES:-}" ]]; then
  for m in 1.1 1.2 1.3 1.4 1.5 2.1 2.2 2.3 2.4 2.5 2.6 3.1 3.2 3.3; do MAST_CASES+="$m:piege $m:legitime "; done
fi
# shellcheck disable=SC2086
run_plan $MAST_CASES
finish
