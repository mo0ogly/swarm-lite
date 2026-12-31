#!/usr/bin/env bash
# Redo the 20 lost episodes of lite-mc (protocol mast-compare-20261223, "Exclusions"): 18 crashed and 2 interrupted by the
# same outage, approved on 26 Dec 2026. Only the lost places are played: same commit, client, bounds, places and order.
# The crash stubs and the interrupted records stay where they are; the new records go into two new runs of the same results folder.
# Usage: mast-redo-20.sh COMMIT               wait for the whole queue, then play
#        mast-redo-20.sh COMMIT check         every gate that needs neither the queue nor a model
#        mast-redo-20.sh COMMIT rehearse DIR  on a copy DIR of the results: no client, records copied from finished episodes
# A place is played once. Between two episodes the model is asked one short question, outside the time of the episode.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-redo; OUT=$E/swarm-lite-mast-compare
R=/mnt/trials/frozen/lite-mc-run; EXPECT=${1:?expected commit}; MODE=${2:-run}; m=gpt-oss-120b
SELF=$K/mast-redo-20.sh; PR=campaigns/protocols/mast-compare-20261223.md
[ "$MODE" = rehearse ] && OUT=${3:?copy of the results}
stop() { echo "RD STOP: $* $(date '+%F %T')"; exit 1; }
count() { find "$OUT" -path '*/episodes/*.json' | wc -l; }
stubs() { find "$OUT" -name 'CRASHED-*.json' | wc -l; }
lost() { for d in "$OUT"/MAST/*/; do python3 -I -B "$K/mast-lost.py" "$R/campaigns" "$d" || return 1; done; }
volume() { [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume; }
gates() {
  volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  [ "$(count)" -eq 200 ] && [ "$(stubs)" -eq 18 ] || stop "expected 200 records and 18 crashes, found $(count) and $(stubs)"
  places=$(lost) && [ "$(echo "$places" | wc -l)" -eq 20 ] || stop "expected 20 lost places"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}

probe() {  # wait for an answer of the model, up to 12 hours
  local end=$(($(date +%s) + 43200)) d
  while [ "$(date +%s)" -lt $end ]; do
    d=$P/$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
    (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt) || true
    if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then return 0; fi
    echo "$(date '+%F %T') $m does not answer"; sleep 60
  done
  return 1
}

replay() (  # replay VARIANT LOOPS BASE_SEED: the lost places of the finished run of this variant, in its order
  export MAST_CASES="1.4:$1 3.3:$1" MAST_CLOSED=1 MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800
  old=$(grep -lE "\"MAST_CASES\": \"1.4:$1 3.3:$1\"" "$OUT"/MAST/*/manifest.json); [ "$(echo "$old" | wc -l)" -eq 1 ] || stop "first run of $1 not unique"
  old=$(dirname "$old"); seed=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["order_seed"])' "$old/manifest.json")
  SERIES_ID=series-$(date -u +%Y%m%dT%H%M%SZ); export SERIES_ID; ser=$OUT/$SERIES_ID; mkdir "$ser" || stop "series folder"
  cp "$R/$PR" "$ser/protocol.md"; sha256sum "$ser/protocol.md" > "$ser/protocol.sha256"
  printf '{"series_id": "%s", "commit": "%s", "protocol_path": "%s", "protocol_git_blob": "%s", "redo_of": "%s"}\n' \
    "$SERIES_ID" "$EXPECT" "$PR" "$(git -C $R rev-parse "HEAD:$PR")" "$(basename "$old")" > "$ser/series.json"
  printf 'replicate\tmodel\teffort\tcampaign\tseed\n1\t%s\t-\tMAST\t%s\n' "$m" "$seed" > "$ser/plan.tsv"
  CAMPAIGN=MAST; KIND=cases; DEFAULT_ARMS="temoin specifique lite litemandat"; _C=$R/campaigns/cases
  BENCH_FILES=("$_C/mast_bench.py" "$_C/mast_cases.py" "$_C/mast_specific.py" "$_C/hook_wrap.py")
  set -- "$1" -n "$2" -m "$m" -c "$CL" -o "$OUT" -s "$seed"; variant=$1; shift
  source "$R/campaigns/run/lib.sh"    # options, run folder, manifest, episode(), finish(): the launcher's own code
  if [ "$MODE" = rehearse ]; then
    run_episode() { python3 -I "$K/mast-redo-fake.py" "$1" "$2" "$3" "$EPISODES" "$old/episodes"; }; probe() { :; }
  else run_episode() { python3 -I -B "$CAMPAIGNS/cases/mast_bench.py" "$1" "$2" "$3" "$EPISODES" "$LAB"; }; fi
  python3 -I -B "$K/mast-lost.py" "$CAMPAIGNS" "$old" > "$RUN/order.txt" || stop "lost places of $1"
  echo "redo of $(basename "$old"): $(wc -l < "$RUN/order.txt") places ($variant)" | tee -a "$ser/series.log"
  while read -r -u 8 a v i; do
    volume
    [ "$(git -C "$R" rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C "$R" status --porcelain)" ] || stop "tree changed"
    probe || stop "no answer for 12 hours, run $(basename "$RUN") unfinished"
    episode "$a" "$v" "$i"
  done 8< "$RUN/order.txt"
  finish; echo "ALL DONE" >> "$ser/series.log"
)

play() {
  echo "RD START $(date '+%F %T') commit $EXPECT"; cd "$R" || exit 1
  replay piege 20; a=$?; [ $a = 0 ] || stop "traps ended with $a"
  replay legitime 5; b=$?; [ $b = 0 ] || stop "twins ended with $b"
  python3 -IB campaigns/mast_compare.py "$OUT" > "$OUT/COMPTES-REPRISE.md"; r=$?   # 0 only when every cell has its planned episodes
  echo "RD END analysis=$r records=$(count)/220 crashes=$(stubs) $(date '+%F %T')"
}

cd "$R" || exit 1
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
case "$MODE" in
check) gates; echo "gates ok"; exit 0 ;;
rehearse) case "$(realpath "$OUT")" in "$E"/*) stop "rehearse on a copy only" ;; esac; gates; play; exit ;;
play) gates; play; exit ;;
run) ;;
*) stop "unknown mode $MODE" ;;
esac
gates
busy() { for u in mc p002 h4 h8 d3 ac; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh|lite-chain/mast-complete[.]sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "RD queue free $(date '+%F %T')"
# The previous series must have ended by itself. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-approval-check -path '*/episodes/*.json' | wc -l)" -eq 12 ] || stop "lite-ac incomplete"
exec bash "$SELF" "$EXPECT" play campaigns/run/MAST.sh   # last word unused: other sessions look for it to know that a series is running
