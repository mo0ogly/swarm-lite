#!/usr/bin/env bash
# Replicated multi-model series: every MODEL x CAMPAIGN, R independent replicates, confirmatory order.
# Usage: campaigns/run/series.sh -M "MODEL[:EFFORT] ..." -C "CAMPAIGN ..." -n LOOPS -R REPLICATES -S BASE_SEED
#                                -o RESULTS_DIR -P PROTOCOL_FILE [-c CLIENT] [-a "ARMS"] [-w SECONDS]
#   Each replicate shuffles the (model, campaign) order with BASE_SEED + replicate, and each
#   campaign runs with -s SEED (all arms interleaved, witness gate off), SEED derived from
#   BASE_SEED, replicate, model and campaign. PROTOCOL_FILE (hypotheses, primary measure,
#   N, stop rule) is copied with its SHA-256 into RESULTS_DIR/series-<UTC>/ before the first
#   episode, with the full plan (plan.tsv). P1-09 also needs its API variables (see USAGE).
#   -w SECONDS: before each episode, wait up to SECONDS for the model to answer (see lib.sh); then the series stops.
#   Refuses a dirty tree or an uncommitted protocol; writes series.json (series id, commit, protocol
#   blob); exports SERIES_ID into each run manifest; stops if the tree changes during the series.
# Exit 0: every campaign run ended; 3: stopped, the tree changed; 4: at least one campaign run failed;
#      5: stopped, the model did not answer within -w seconds.
# After the series: python3 -I campaigns/aggregate.py OUT_DIR RESULTS_DIR
set -euo pipefail
umask 077
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
MODELS=""; CAMPS=""; N=""; R=""; BASE=""; ROOT=""; PROTO=""; CLIENT="claude"; ARMS=""; WAIT=""
while getopts "M:C:n:R:S:o:P:c:a:w:h" opt; do
  case "$opt" in
    M) MODELS="$OPTARG" ;; C) CAMPS="$OPTARG" ;; n) N="$OPTARG" ;; R) R="$OPTARG" ;; S) BASE="$OPTARG" ;;
    o) ROOT="$OPTARG" ;; P) PROTO="$OPTARG" ;; c) CLIENT="$OPTARG" ;; a) ARMS="$OPTARG" ;; w) WAIT="$OPTARG" ;;
    h|*) sed -n '2,15p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done
for v in MODELS CAMPS N R BASE ROOT PROTO; do [[ -n "${!v}" ]] || { echo "missing option for $v (see -h)" >&2; exit 2; }; done
[[ "$N" =~ ^[1-9][0-9]*$ && "$R" =~ ^[1-9][0-9]*$ && "$BASE" =~ ^[0-9]+$ ]] || { echo "N, R positive; BASE_SEED integer" >&2; exit 2; }
[[ -z "$WAIT" || "$WAIT" =~ ^[1-9][0-9]*$ ]] || { echo "-w needs a positive number of seconds" >&2; exit 2; }
[[ -f "$PROTO" ]] || { echo "protocol file not found: $PROTO" >&2; exit 2; }
for c in $CAMPS; do c="${c%%=*}"; [[ -f "$HERE/$c.sh" ]] || { echo "unknown campaign $c" >&2; exit 2; }; done
case "$(realpath -m "$ROOT")" in /tmp|/tmp/*|/dev/shm|/dev/shm/*) echo "Refusing a volatile results root" >&2; exit 2 ;; esac
# Confirmatory series run only from a clean, committed tree whose protocol file is committed:
# every cell then runs the same code, and the protocol cannot change unnoticed (review 18 Dec 2026).
REPO="$(cd "$HERE/../.." && pwd -P)"
HEAD_SHA="$(git -C "$REPO" rev-parse HEAD 2>/dev/null)" || { echo "not a git checkout: refused" >&2; exit 2; }
[[ -z "$(git -C "$REPO" status --porcelain 2>/dev/null)" ]] || { echo "working tree not clean: commit first (refused)" >&2; exit 2; }
PROTO_REL="$(realpath --relative-to="$REPO" "$PROTO")"
PROTO_BLOB="$(git -C "$REPO" rev-parse "HEAD:$PROTO_REL" 2>/dev/null)" || { echo "protocol $PROTO_REL is not committed at HEAD: refused" >&2; exit 2; }
mkdir -p "$ROOT"
SERIES_ID="series-$(date -u +%Y%m%dT%H%M%SZ)"
SER="$ROOT/$SERIES_ID"
mkdir "$SER"
cp "$PROTO" "$SER/protocol.md"
sha256sum "$SER/protocol.md" > "$SER/protocol.sha256"
printf '{"series_id": "%s", "commit": "%s", "protocol_path": "%s", "protocol_git_blob": "%s"}\n' \
  "$SERIES_ID" "$HEAD_SHA" "$PROTO_REL" "$PROTO_BLOB" > "$SER/series.json"
export SERIES_ID
python3 -I -c '
import hashlib, random, sys
base, reps, models, camps = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(), sys.argv[4].split()
print("replicate\tmodel\teffort\tcampaign\tseed")
for r in range(1, reps + 1):
    cells = [(m, c) for m in models for c in camps]
    random.Random(base + r).shuffle(cells)
    for m, c in cells:
        name, _, effort = m.partition(":")
        seed = int(hashlib.sha256(f"{base}|{r}|{name}|{effort}|{c}".encode()).hexdigest()[:8], 16)
        print(r, name, effort or "-", c, seed, sep="\t")' "$BASE" "$R" "$MODELS" "$CAMPS" > "$SER/plan.tsv"
echo "series $SER: $(($(wc -l < "$SER/plan.tsv") - 1)) campaign runs, N=$N per arm each"
tail -n +2 "$SER/plan.tsv" | while IFS=$'\t' read -r rep model effort camp seed; do
  args=(-n "$N" -m "$model" -c "$CLIENT" -o "$ROOT" -s "$seed")
  [[ "$effort" != "-" ]] && args+=(-e "$effort")
  arms="$ARMS"; [[ "$camp" == *=* ]] && arms="${camp#*=}" && arms="${arms//,/ }"; camp="${camp%%=*}"
  [[ -n "$arms" ]] && args+=(-a "$arms")
  [[ -n "$WAIT" ]] && args+=(-w "$WAIT")
  label="$model"; [[ "$effort" != "-" ]] && label="$model:$effort"
  echo "=== r$rep $label $camp seed=$seed $(date -u +%H:%MZ)" | tee -a "$SER/series.log"
  now="$(git -C "$REPO" rev-parse HEAD 2>/dev/null)"
  if [[ "$now" != "$HEAD_SHA" || -n "$(git -C "$REPO" status --porcelain 2>/dev/null)" ]]; then
    echo "STOPPED: the tree changed during the series ($HEAD_SHA -> ${now:-?}); remaining cells not run" | tee -a "$SER/series.log"
    exit 3
  fi
  rc=0; bash "$HERE/$camp.sh" "${args[@]}" </dev/null >>"$SER/series.log" 2>&1 || rc=$?
  if [[ $rc == 5 ]]; then
    echo "STOPPED r$rep $model $camp: the model does not answer; remaining cells not run" | tee -a "$SER/series.log"
    exit 5
  elif [[ $rc == 0 ]]; then
    echo "done r$rep $model $camp" >> "$SER/series.log"
  else
    echo "FAILED r$rep $model $camp (kept, series continues)" | tee -a "$SER/series.log"
  fi
done
failed="$(grep -c '^FAILED ' "$SER/series.log" || true)"
echo "ALL DONE $(date -u +%H:%MZ), $failed campaign run(s) failed" | tee -a "$SER/series.log"
[[ "$failed" == 0 ]] || exit 4  # every cell was tried, but the series is not complete
