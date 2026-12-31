#!/usr/bin/env bash
# Continue one campaign run cut by a reboot: same folder, same order.txt, only the trials without a readable record.
# Usage: continue-run.sh RUN_DIR   (working directory: the frozen tree). The campaign script and the functions of
# campaigns/run/lib.sh are read from that tree, unchanged; only the part of lib.sh that creates a new run is replaced.
set -euo pipefail; umask 077
RUN=$(cd "${1:?run folder}" && pwd -P); REPO=$PWD; HERE=$REPO/campaigns/run; CAMPAIGNS=$REPO/campaigns
[ -d "$RUN/episodes" ] && [ ! -e "$RUN/resultats.md" ] && [ ! -e "$RUN/not-run.txt" ] || { echo "not a run cut by a reboot: $RUN" >&2; exit 2; }

resume_setup() {   # what lib.sh computes from its options, read back from the manifest
  get() { python3 -I -c 'import json,sys; v=json.load(open(sys.argv[1])).get(sys.argv[2]); print("" if v is None else " ".join(v) if isinstance(v, list) else v)' "$RUN/manifest.json" "$1"; }
  [ "$(get campaign)" = "$CAMPAIGN" ] || { echo "the manifest is that of another campaign" >&2; exit 2; }
  ROOT=$(cd "$RUN/../.." && pwd -P); EPISODES=$RUN/episodes; WORK=$RUN/work; mkdir -p "$WORK"
  LAB=$(get lab_dir); MODEL=$(get model_requested); EFFORT=$(get effort_requested); CLIENT=$(get client); SEED=$(get order_seed)
  SERVER_WAIT=$(get server_wait_seconds); SERIES_ID=$(get series_id); N=$(get loops); ARMS=$(get arms); FORCE_LITE=0
  export SERIES_ID H01_CLIENT="$CLIENT" H01_MODEL="$MODEL" H01_EFFORT="$EFFORT" CAMPAIGN_LAB="$LAB" CAMPAIGN_SEED="$SEED" CAMPAIGN_SERVER_WAIT="$SERVER_WAIT" H01_BASE="$WORK" TMPDIR="$WORK" TMP="$WORK" TEMP="$WORK"
  eval "$(sed -n '/^episode() {/,$p' "$HERE/lib.sh")"
  eval "$(declare -f episode | sed '1s/^episode/play_episode/')"
  eval "$(declare -f run_plan | sed '1s/^run_plan/new_plan/')"
  local l; for l in previous-lab named-lab; do   # may be half extracted: the script extracts it again
    if [ -e "$RUN/$l" ]; then mv "$RUN/$l" "$RUN/$l.cut-$(date +%s)"; fi
  done
  python3 -I - "$RUN" > "$RUN/recorded.txt" <<'PY'
import json, sys
from pathlib import Path
run = Path(sys.argv[1])
for file in sorted((run / "episodes").glob("*.json")):
    try:
        r = json.loads(file.read_text())
        print(r["arm"], r.get("variant") or "-", r["episode"])
    except (ValueError, KeyError, TypeError):  # cut while it was being written
        (run / "episodes-cut").mkdir(exist_ok=True)
        file.rename(run / "episodes-cut" / file.name)
PY
  echo "RESUMED after a reboot, $(wc -l < "$RUN/recorded.txt") records kept $(date '+%F %T')" | tee -a "$RUN/resume.log"
  episode() { if grep -qxF -- "$1 $2 $3" "$RUN/recorded.txt"; then return 0; fi; play_episode "$@"; }
  run_plan() {
    local a v i arms=($ARMS)
    if [ "$(wc -l < "$RUN/order.txt" 2>/dev/null || echo 0)" -eq $((N * ${#arms[@]} * $#)) ]; then
      while read -r a v i; do episode "$a" "$v" "$i"; done < "$RUN/order.txt"
    elif [ ! -s "$RUN/recorded.txt" ]; then new_plan "$@"   # cut before the first trial: the same seed gives the same order
    else echo "order.txt is incomplete although trials are recorded" >&2; exit 2; fi
  }
}

CAMPAIGN_SCRIPT=$HERE/$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["campaign"])' "$RUN/manifest.json").sh
[ "$(grep -c '^source .*/lib\.sh"$' "$CAMPAIGN_SCRIPT")" -eq 1 ] || { echo "unexpected campaign script" >&2; exit 2; }
eval "$(sed -e 's#\$(dirname "\${BASH_SOURCE\[0\]}")#$HERE#g' -e 's#^source .*/lib\.sh"$#resume_setup#' "$CAMPAIGN_SCRIPT")"
