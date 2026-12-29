#!/usr/bin/env bash
# Continue one P0-04v2 run cut by a host reboot: same folder, same order.txt, only the episodes without a record.
# Usage: p004-continue.sh RUN_DIR    (working directory: the frozen tree). The functions are those of campaigns/run/lib.sh, unchanged.
set -euo pipefail; umask 077
RUN=${1:?run folder}; REPO=$PWD; HERE=$REPO/campaigns/run; CAMPAIGNS=$REPO/campaigns; LAB=$REPO/integrations/continuity-lab
CAMPAIGN=P0-04v2; ROOT=$(cd "$RUN/../.." && pwd -P); EPISODES=$RUN/episodes; WORK=$RUN/work
[ -d "$EPISODES" ] && [ -s "$RUN/order.txt" ] && [ ! -e "$RUN/resultats.md" ] || { echo "not an interrupted run: $RUN" >&2; exit 2; }
get() { python3 -I -c 'import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]; print("" if v is None else v)' "$RUN/manifest.json" "$1"; }
MODEL=$(get model_requested); EFFORT=$(get effort_requested); CLIENT=$(get client); SEED=$(get order_seed); SERVER_WAIT=$(get server_wait_seconds); SERIES_ID=$(get series_id); N=$(get loops)
export SERIES_ID H01_CLIENT="$CLIENT" H01_MODEL="$MODEL" H01_EFFORT="$EFFORT" CAMPAIGN_LAB="$LAB" CAMPAIGN_SEED="$SEED" CAMPAIGN_SERVER_WAIT="$SERVER_WAIT" H01_BASE="$WORK" TMPDIR="$WORK" TMP="$WORK" TEMP="$WORK"
export CASE_FULL_TOOLS=1 CASE_CLOSED=1
_C=$CAMPAIGNS/cases
BENCH_FILES=("$_C/case_bench.py" "$_C/hard_cases.py" "$_C/indep_write_guard.py" "$_C/indep_outside_guard.py" "$_C/act_log.py" "$_C/hook_wrap.py" "$_C/../closed_client.py")
eval "$(sed -n '/^episode() {/,$p' "$HERE/lib.sh")"
run_episode() { python3 -I -B "$CAMPAIGNS/cases/case_bench.py" "$1" P0-04v2 "$3" "$EPISODES" "$LAB" "$2"; }
echo "RESUMED after a host reboot, $(find "$EPISODES" -name '*.json' | wc -l) records kept $(date '+%F %T')" | tee -a "$RUN/resume.log" "$ROOT/$SERIES_ID/series.log"
while read -r a v i; do
  [ -e "$EPISODES/P0-04v2-$v-$a-$i.json" ] || [ -e "$EPISODES/CRASHED-$a-$v-$i.json" ] || episode "$a" "$v" "$i"
done < "$RUN/order.txt"
finish
