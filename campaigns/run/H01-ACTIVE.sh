#!/usr/bin/env bash
# Campaign H01-ACTIVE: fire during an active turn (expect 7), then after it ends
# Usage: campaigns/run/H01-ACTIVE.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/H01-ACTIVE/<run>/resultats.md
CAMPAIGN="H01-ACTIVE"; KIND="h01_active"; DEFAULT_ARMS="lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../h01/h01_active_probe.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/h01/h01_active_probe.py" "$LAB" "$WORK" "$EPISODES/active-$3" && mv "$EPISODES/active-$3/active-probe-1.json" "$EPISODES/lite-active-$3.json" && rmdir "$EPISODES/active-$3"; }
for i in $(seq 1 "$N"); do episode lite active "$i"; done
finish
