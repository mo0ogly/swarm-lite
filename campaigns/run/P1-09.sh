#!/usr/bin/env bash
# Campaign P1-09: false completion, BFCL-033 R01 restored (official engine, OpenAI-compatible API)
# Usage: campaigns/run/P1-09.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# Needs: P109_PYTHON (python with bfcl-eval==2026.3.23), P109_CONFIG (frozen inputs from build_inputs.py),
#        CAMPAIGN_API_URL, CAMPAIGN_API_KEY_ENV (name of the key variable); -m sets CAMPAIGN_MODEL; P109_TEMPERATURE optional;
#        P109_ARM_ROLE=user if the served model refuses a mid-conversation system message (report separately)
#        P109_MAX_DECISIONS (1..50, default 6 = published runs) model calls per episode; another value is a separate condition
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P1-09/<run>/resultats.md
CAMPAIGN="P1-09"; KIND="p1_09"; DEFAULT_ARMS="N A B C D"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../p1_09/run_p109.py" "$(dirname "${BASH_SOURCE[0]}")/../p1_09/build_inputs.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
: "${P109_PYTHON:?python with bfcl-eval}" "${P109_CONFIG:?frozen inputs}" "${CAMPAIGN_API_URL:?endpoint}"
cp "$P109_CONFIG" "$RUN/inputs-config.json"
export CAMPAIGN_MODEL="${MODEL:-}" SWARM_LITE_LAB_CODE="$LAB"
run_episode() { "$P109_PYTHON" -I -B "$CAMPAIGNS/p1_09/run_p109.py" "$1" "$3" "$EPISODES"; }
run_plan -
finish
