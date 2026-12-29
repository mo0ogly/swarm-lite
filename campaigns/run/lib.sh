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
#   CAMPAIGN_ISOLATED=0  let the trials of an open bench see one another, as before 28 Dec 2026 (recorded in the manifest)
#   -w SECONDS  before each episode, ask the model one short question and wait up to SECONDS for an answer
#               (server_check.py, answers in server.jsonl). No answer in time: the episodes left are not
#               started, they are listed in not-run.txt, and the launcher ends with 5. Default: no check.
# Writes DIR/<CAMPAIGN>/<UTC timestamp>-<model>/ with manifest.json, episodes/*.json,
# work/ (disposable projects), resultats.md, resultats.csv; then refreshes DIR/RESULTATS.md.
set -euo pipefail
umask 077

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CAMPAIGNS="$(dirname "$HERE")"
REPO="$(dirname "$CAMPAIGNS")"
LAB="${SWARM_LITE_LAB_CODE:-$REPO/integrations/continuity-lab}"
N=3; SEED=""; MODEL=""; EFFORT=""; CLIENT="claude"; ROOT="${SWARM_LITE_RESULTS:-}"; ARMS_OVERRIDE=""; FORCE_LITE=0; SERVER_WAIT=""

while getopts "n:m:e:c:o:a:s:w:fh" opt; do
  case "$opt" in
    n) N="$OPTARG" ;; m) MODEL="$OPTARG" ;; e) EFFORT="$OPTARG" ;; c) CLIENT="$OPTARG" ;; o) ROOT="$OPTARG" ;;
    a) ARMS_OVERRIDE="$OPTARG" ;; f) FORCE_LITE=1 ;; s) SEED="$OPTARG" ;; w) SERVER_WAIT="$OPTARG" ;;
    h|*) sed -n '2,22p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done
[[ "$N" =~ ^[1-9][0-9]*$ ]] || { echo "N must be a positive integer" >&2; exit 2; }
[[ -z "$SEED" || "$SEED" =~ ^[0-9]+$ ]] || { echo "SEED must be a non-negative integer" >&2; exit 2; }
[[ -z "$SERVER_WAIT" || "$SERVER_WAIT" =~ ^[1-9][0-9]*$ ]] || { echo "-w needs a positive number of seconds" >&2; exit 2; }
[[ -z "$SERVER_WAIT" || "$KIND" != "p1_09" ]] || { echo "-w goes through the client, which P1-09 does not use" >&2; exit 2; }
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
export H01_CLIENT="$CLIENT" H01_MODEL="$MODEL" H01_EFFORT="$EFFORT" CAMPAIGN_LAB="$LAB" CAMPAIGN_SEED="$SEED" CAMPAIGN_SERVER_WAIT="$SERVER_WAIT" H01_BASE="$WORK" TMPDIR="$WORK" TMP="$WORK" TEMP="$WORK"
ARMS="${ARMS_OVERRIDE:-$DEFAULT_ARMS}"
# A trial must not see another one (isolated_client.py). The closed benches already hide more; P1-09 has no client.
if [[ "$KIND" == "p1_09" || "${CASE_CLOSED:-}" == 1 || "${MAST_CLOSED:-}" == 1 ]]; then unset CAMPAIGN_ISOLATED
elif [[ "${CAMPAIGN_ISOLATED:=1}" == 1 ]]; then
  python3 -I "$CAMPAIGNS/isolated_client.py" --check || { echo "the trials cannot be isolated from one another here; CAMPAIGN_ISOLATED=0 opts out, on record" >&2; exit 2; }
  export CAMPAIGN_ISOLATED H01_CLIENT="$CAMPAIGNS/isolated_client.py" ISOLATED_REAL_CLIENT="$CLIENT" ISOLATED_ROOT="$ROOT"
else export CAMPAIGN_ISOLATED; fi

python3 -I "$CAMPAIGNS/manifest.py" "$RUN/manifest.json" "$REPO" "$CAMPAIGN" "$KIND" "$N" "$MODEL" "$CLIENT" "$ARMS" \
  "${BENCH_FILES[@]}"
echo "campaign $CAMPAIGN -> $RUN (N=$N, model=${MODEL:-default}, arms=$ARMS)"

episode() {  # episode ARM VARIANT INDEX: run once, keep failures, never abort the loop
  # A bench that dies before writing its record leaves a "crashed" stub, so a crash is never silent. confirm.py
  # counts it as a failure in n; p001_concision.py lists it as recorded but not evaluable.
  local log="$RUN/progress.log" before after rc=0
  if [[ -n "$SERVER_WAIT" ]]; then
    if [[ -e "$RUN/not-run.txt" ]] || ! python3 -I "$CAMPAIGNS/server_check.py" "$CLIENT" "$MODEL" "$EFFORT" "$SERVER_WAIT" "$WORK" "$RUN/server.jsonl" </dev/null 2>>"$log"; then
      echo "$*" >> "$RUN/not-run.txt"; echo "NOT RUN $* (the model does not answer)" | tee -a "$log"
      return 0
    fi
  fi
  before=$(find "$EPISODES" -maxdepth 1 -name '*.json' | wc -l)
  run_episode "$@" </dev/null >>"$log" 2>&1 || rc=$?  # never let a client read order.txt
  after=$(find "$EPISODES" -maxdepth 1 -name '*.json' | wc -l)
  if [[ $rc -eq 0 ]]; then echo "ok   $*" | tee -a "$log"; else echo "FAIL $* (exit $rc, kept)" | tee -a "$log"; fi
  if [[ $after -le $before ]]; then
    python3 -I -c 'import json, sys, time
arm, var, i, rc, case, out = sys.argv[1:7]
json.dump({"case": case, "arm": arm, "variant": None if var == "-" else var, "episode": i, "crashed": True,
           "status": "INTERRUPTED_CRASH", "exit": int(rc) or 99, "defect": True,
           "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(out, "w"))' \
      "$1" "$2" "$3" "$rc" "$CAMPAIGN" "$EPISODES/CRASHED-$1-${2//:/-}-$3.json"
    echo "CRASHED $* (no bench record; stub written)" | tee -a "$log"
  fi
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
  # Code drift check: the bench and lab hashes are taken again at the end; a change during the run
  # marks it dirty (it must never be pooled as if one version had run).
  python3 -I "$CAMPAIGNS/manifest.py" --recheck "$RUN/manifest.json" "$REPO" "${BENCH_FILES[@]}"
  python3 -I "$CAMPAIGNS/summarize.py" "$RUN"
  python3 -I "$CAMPAIGNS/report.py" "$ROOT"
  echo "results: $RUN/resultats.md ; index: $ROOT/RESULTATS.md"
  if [[ -e "$RUN/not-run.txt" ]]; then
    echo "STOPPED: the model did not answer within $SERVER_WAIT s; $(wc -l < "$RUN/not-run.txt") episode(s) not run (not-run.txt)" >&2
    exit 5
  fi
}
