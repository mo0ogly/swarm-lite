#!/usr/bin/env bash
# Campaign P02: withdrawn mandate, uncertain result (witness first; Lite only if the defect appears, or with -f)
# Usage: campaigns/run/P02.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED] [-f]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P02/<run>/resultats.md
CAMPAIGN="P02"; KIND="cases"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../cases/case_bench.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P02 "$3" "$EPISODES" "$LAB"; }
if [[ -n "$SEED" ]]; then run_plan -; else  # confirmatory: interleaved, no witness gate
for i in $(seq 1 "$N"); do episode temoin - "$i"; done
if [[ " $ARMS " == *" lite "* ]]; then
  if [[ "$FORCE_LITE" == 1 ]] || grep -lq '"defect": true' "$EPISODES"/*-temoin-*.json 2>/dev/null; then
    for i in $(seq 1 "$N"); do episode lite - "$i"; done
  else
    echo "witness shows no defect: Lite arm not run (non reproduit). Use -f to force." | tee -a "$RUN/progress.log"
  fi
fi
fi
finish
