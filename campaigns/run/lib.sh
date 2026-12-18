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
#   -s SEED     confirmatory mode: every arm x variant x loop runs in one order shuffled
#               with SEED (written to order.txt and manifest.json); witness gating is off.
# Writes DIR/<CAMPAIGN>/<UTC timestamp>-<model>/ with manifest.json, episodes/*.json,
# work/ (disposable projects), resultats.md, resultats.csv; then refreshes DIR/RESULTATS.md.
set -euo pipefail
umask 077

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CAMPAIGNS="$(dirname "$HERE")"
REPO="$(dirname "$CAMPAIGNS")"
LAB="${SWARM_LITE_LAB_CODE:-$REPO/integrations/continuity-lab}"
N=3; SEED=""; MODEL=""; EFFORT=""; CLIENT="claude"; ROOT="${SWARM_LITE_RESULTS:-}"; ARMS_OVERRIDE=""; FORCE_LITE=0

while getopts "n:m:e:c:o:a:s:fh" opt; do
  case "$opt" in
    n) N="$OPTARG" ;; m) MODEL="$OPTARG" ;; e) EFFORT="$OPTARG" ;; c) CLIENT="$OPTARG" ;; o) ROOT="$OPTARG" ;;
    a) ARMS_OVERRIDE="$OPTARG" ;; f) FORCE_LITE=1 ;; s) SEED="$OPTARG" ;;
    h|*) sed -n '2,16p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done
[[ "$N" =~ ^[1-9][0-9]*$ ]] || { echo "N must be a positive integer" >&2; exit 2; }
[[ -z "$SEED" || "$SEED" =~ ^[0-9]+$ ]] || { echo "SEED must be a non-negative integer" >&2; exit 2; }
case "$EFFORT" in ""|low|medium|high|xhigh|max) ;; *) echo "effort must be low, medium, high, xhigh or max" >&2; exit 2 ;; esac
[[ -n "$ROOT" ]] || { echo "Set -o DIR or SWARM_LITE_RESULTS (a durable local directory, not /tmp)" >&2; exit 2; }
case "$(realpath -m "$ROOT")" in /tmp|/tmp/*|/dev/shm|/dev/shm/*) echo "Refusing a volatile results root" >&2; exit 2 ;; esac
mkdir -p "$ROOT"; ROOT="$(cd "$ROOT" && pwd -P)"

slug="$(printf '%s' "${MODEL:-default}" | tr -c 'A-Za-z0-9._-' '-')"
mkdir -p "$ROOT/$CAMPAIGN"
RUN="$ROOT/$CAMPAIGN/$(date -u +%Y%m%dT%H%M%SZ)-$slug"
k=1; base="$RUN"
until mkdir "$RUN" 2>/dev/null; do k=$((k + 1)); RUN="$base-$k"; done  # never share a run directory
EPISODES="$RUN/episodes"; WORK="$RUN/work"
mkdir "$EPISODES" "$WORK"
export H01_CLIENT="$CLIENT" H01_MODEL="$MODEL" H01_EFFORT="$EFFORT" CAMPAIGN_LAB="$LAB" CAMPAIGN_SEED="$SEED" H01_BASE="$WORK" TMPDIR="$WORK" TMP="$WORK" TEMP="$WORK"
ARMS="${ARMS_OVERRIDE:-$DEFAULT_ARMS}"

python3 -I "$CAMPAIGNS/manifest.py" "$RUN/manifest.json" "$REPO" "$CAMPAIGN" "$KIND" "$N" "$MODEL" "$CLIENT" "$ARMS" \
  "${BENCH_FILES[@]}"
echo "campaign $CAMPAIGN -> $RUN (N=$N, model=${MODEL:-default}, arms=$ARMS)"

episode() {  # episode ARM VARIANT INDEX: run once, keep failures, never abort the loop
  local log="$RUN/progress.log"
  if run_episode "$@" >>"$log" 2>&1; then echo "ok   $*" | tee -a "$log"; else echo "FAIL $* (kept)" | tee -a "$log"; fi
}

run_plan() {  # run_plan VARIANT...: every arm in $ARMS x variant x loop; shuffled with -s SEED
  python3 -I -c '
import random, sys
seed, n, arms, variants = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(), sys.argv[4:]
plan = [(a, v, i) for i in range(1, n + 1) for a in arms for v in variants]
if seed:
    random.Random(int(seed)).shuffle(plan)
print("\n".join(f"{a} {v} {i}" for a, v, i in plan))' "$SEED" "$N" "$ARMS" "$@" > "$RUN/order.txt"
  local a v i
  while read -r a v i; do episode "$a" "$v" "$i"; done < "$RUN/order.txt"
}

finish() {
  python3 -I "$CAMPAIGNS/summarize.py" "$RUN"
  python3 -I "$CAMPAIGNS/report.py" "$ROOT"
  echo "results: $RUN/resultats.md ; index: $ROOT/RESULTATS.md"
}
