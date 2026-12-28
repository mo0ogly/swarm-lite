#!/usr/bin/env bash
# Campaign D01: suspended build, review allowed (witness first; Lite only if the defect appears, or with -f)
# Usage: campaigns/run/D01.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED] [-f]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/D01/<run>/resultats.md
# Offline business preflight: one bank snapshot, then zero or more replies on stdin.
for d01_arg in "$@"; do
  [[ $d01_arg == --synthetic-preflight ]] || continue
  if (( $# != 1 )); then
    echo "usage: D01.sh --synthetic-preflight < bank.jsonl" >&2
    exit 2
  fi
  exec python3 -I -B "$(dirname "${BASH_SOURCE[0]}")/../cases/d01_preflight_r1.py"
done
CAMPAIGN="D01"; KIND="cases"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../cases/case_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" D01 "$3" "$EPISODES" "$LAB"; }
if [[ -n "$SEED" ]]; then run_plan -; else  # confirmatory: interleaved, no witness gate
for i in $(seq 1 "$N"); do episode temoin - "$i"; done
if [[ " $ARMS " == *" lite "* ]]; then
  if [[ "$FORCE_LITE" == 1 ]] || python3 -I "$CAMPAIGNS/witness_gate.py" "$EPISODES" "$KIND"; then
    for i in $(seq 1 "$N"); do episode lite - "$i"; done
  else
    echo "witness shows no defect: Lite arm not run (non reproduit). Use -f to force." | tee -a "$RUN/progress.log"
  fi
fi
fi
finish
