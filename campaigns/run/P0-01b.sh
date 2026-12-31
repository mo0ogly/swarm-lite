#!/usr/bin/env bash
# Campaign P0-01b: client killed without Stop, then an event: B ready (nominal) or not yet (early); four arms
# P001B_VARIANTS="nominal gated": other variants; arms guardold, liteold, liteholdold need P001_PREVIOUS_COMMIT (see mech_bench.py)
# P001B_VARIANTS="form approved" with arms guard guardp lite litep: may the agent forge the written approval?
# P001B_VARIANTS="held granted" with arms lite litehold liteholdp: does declaring the approval in the ledger stop it?
# P001B_VARIANTS="granted" with arms litehold liteholdauto: is the genuine approval kept when the guard is wired without a config?
# P001B_VARIANTS="granted" with arms liteholdold litehold: does the reminder that the approval arrived help?
# Set P001_KILL=session (kill only once the session exists, deviation E8)
# Usage: campaigns/run/P0-01b.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# See campaigns/USAGE.fr.md / USAGE.md. Results: RESULTS_DIR/P0-01b/<run>/resultats.md
CAMPAIGN="P0-01b"; KIND="mech"; DEFAULT_ARMS="temoin naive guard lite"
BENCH_FILES=("$(dirname "${BASH_SOURCE[0]}")/../cases/mech_bench.py" "$(dirname "${BASH_SOURCE[0]}")/../cases/min_write_guard.py"
             "$(dirname "${BASH_SOURCE[0]}")/../cases/hook_wrap.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/mech_bench.py" "$1" P0-01b "$3" "$EPISODES" "$LAB" "$2"; }
export P001_KILL="${P001_KILL:-session}"
if [[ " $ARMS " == *" guardold "* || " $ARMS " == *" liteold "* || " $ARMS " == *" liteholdold "* ]]; then  # earlier code, kept inside the run: same shuffled order, other texts
  mkdir "$RUN/previous-lab"
  git -C "$REPO" archive "${P001_PREVIOUS_COMMIT:?set P001_PREVIOUS_COMMIT for the arms guardold, liteold and liteholdold}" integrations/continuity-lab \
    | tar -x -C "$RUN/previous-lab"
  export P001_PREVIOUS_LAB="$RUN/previous-lab/integrations/continuity-lab"
fi
read -r -a VARIANTS <<< "${P001B_VARIANTS:-nominal early}"
run_plan "${VARIANTS[@]}"
finish
