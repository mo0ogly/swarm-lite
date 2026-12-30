#!/usr/bin/env bash
# Complete the MAST comparison after two network outages (protocol mast-compare-20261223, "Exclusions"). 44 episodes, four arms:
# mast_compare.py refuses a run with fewer arms. n = the largest number of lost episodes of a cell, for each case and variant.
# Usage: mast-complete.sh COMMIT [check]     check: every gate that needs neither the queue nor a model, then exit.
# NOT approved yet: to be started only on approval. Waits for the whole queue to end.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-mc2; OUT=$E/swarm-lite-mast-compare
R=/mnt/trials/frozen/lite-mc-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b
stop() { echo "M2 STOP: $* $(date '+%F %T')"; exit 1; }
count() { find "$OUT" -path '*/episodes/*.json' | wc -l; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  [ "$(count)" -eq 200 ] || stop "results folder does not hold the 200 first episodes"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
busy() { for u in mc p002 h4 h8 d3 ac; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "M2 queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
probe() {   # before each cell: an outage between two cells is waited out instead of losing episodes
  local n=0 d
  while :; do
    d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
    (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
    if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; return; fi
    echo "$(date '+%F %T') $m probe failed"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
  done
}
echo "M2 START $(date '+%F %T') commit $EXPECT"; rc=0
export MAST_CLOSED=1 MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800
run() { probe; MAST_CASES="$1" bash campaigns/run/series.sh -M $m -C MAST -n "$2" -R 1 -S "$3" -P campaigns/protocols/mast-compare-20261223.md -c "$CL" -o "$OUT" || rc=$?; }
run 1.4:piege 4 20270106
run 3.3:piege 5 20270106
run "1.4:legitime 3.3:legitime" 1 20270107
echo "M2 END rc=$rc episodes=$(count)/244 $(date '+%F %T')"
