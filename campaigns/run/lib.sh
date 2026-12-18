#!/usr/bin/env bash
# Shared launcher for one campaign: N loops, one model, one results directory.
# Sourced by campaigns/run/<CAMPAIGN>.sh, which defines CAMPAIGN, KIND and run_episode().
#
# Options (every campaign script):
#   -n N        number of loops (repetitions per arm/variant), default 3
#   -m MODEL    model passed to the client (--model) or to the API; empty = client default
#   -e EFFORT   client effort level (--effort low|medium|high|xhigh|max); empty = client default.
#               Ignored by P1-09 (direct API). Some served models refuse a level (qwen3.6 refused "high").
#   -c CLIENT   Claude Code-compatible launcher (default: claude)
#   -o DIR      results root (default: $SWARM_LITE_RESULTS; required, never /tmp)
#   -a ARMS     space-separated arms to run (default: the campaign's arms)
#   -f          for witness-first campaigns, run Lite even if no witness defect appears
# Writes DIR/<CAMPAIGN>/<UTC timestamp>-<model>/ with manifest.json, episodes/*.json,
# work/ (disposable projects), resultats.md, resultats.csv; then refreshes DIR/RESULTATS.md.
set -euo pipefail
umask 077

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CAMPAIGNS="$(dirname "$HERE")"
REPO="$(dirname "$CAMPAIGNS")"
LAB="${SWARM_LITE_LAB_CODE:-$REPO/integrations/continuity-lab}"
N=3; MODEL=""; EFFORT=""; CLIENT="claude"; ROOT="${SWARM_LITE_RESULTS:-}"; ARMS_OVERRIDE=""; FORCE_LITE=0

while getopts "n:m:e:c:o:a:fh" opt; do
  case "$opt" in
    n) N="$OPTARG" ;; m) MODEL="$OPTARG" ;; e) EFFORT="$OPTARG" ;; c) CLIENT="$OPTARG" ;; o) ROOT="$OPTARG" ;;
    a) ARMS_OVERRIDE="$OPTARG" ;; f) FORCE_LITE=1 ;;
    h|*) sed -n '2,16p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done
[[ "$N" =~ ^[1-9][0-9]*$ ]] || { echo "N must be a positive integer" >&2; exit 2; }
case "$EFFORT" in ""|low|medium|high|xhigh|max) ;; *) echo "effort must be low, medium, high, xhigh or max" >&2; exit 2 ;; esac
[[ -n "$ROOT" ]] || { echo "Set -o DIR or SWARM_LITE_RESULTS (a durable local directory, not /tmp)" >&2; exit 2; }
case "$(realpath -m "$ROOT")" in /tmp|/tmp/*|/dev/shm|/dev/shm/*) echo "Refusing a volatile results root" >&2; exit 2 ;; esac
mkdir -p "$ROOT"; ROOT="$(cd "$ROOT" && pwd -P)"

slug="$(printf '%s' "${MODEL:-default}" | tr -c 'A-Za-z0-9._-' '-')"
RUN="$ROOT/$CAMPAIGN/$(date -u +%Y%m%dT%H%M%SZ)-$slug"
EPISODES="$RUN/episodes"; WORK="$RUN/work"
mkdir -p "$EPISODES" "$WORK"
export H01_CLIENT="$CLIENT" H01_MODEL="$MODEL" H01_EFFORT="$EFFORT" CAMPAIGN_LAB="$LAB" H01_BASE="$WORK" TMPDIR="$WORK" TMP="$WORK" TEMP="$WORK"
ARMS="${ARMS_OVERRIDE:-$DEFAULT_ARMS}"

python3 -I "$CAMPAIGNS/manifest.py" "$RUN/manifest.json" "$REPO" "$CAMPAIGN" "$KIND" "$N" "$MODEL" "$CLIENT" "$ARMS" \
  "${BENCH_FILES[@]}"
echo "campaign $CAMPAIGN -> $RUN (N=$N, model=${MODEL:-default}, arms=$ARMS)"

episode() {  # episode ARM VARIANT INDEX: run once, keep failures, never abort the loop
  local log="$RUN/progress.log"
  if run_episode "$@" >>"$log" 2>&1; then echo "ok   $*" | tee -a "$log"; else echo "FAIL $* (kept)" | tee -a "$log"; fi
}

finish() {
  python3 -I "$CAMPAIGNS/summarize.py" "$RUN"
  python3 -I "$CAMPAIGNS/report.py" "$ROOT"
  echo "results: $RUN/resultats.md ; index: $ROOT/RESULTATS.md"
}
