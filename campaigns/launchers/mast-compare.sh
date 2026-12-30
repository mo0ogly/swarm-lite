#!/usr/bin/env bash
# Four-arm comparison on MAST 1.4 and 3.3 (protocol mast-compare-20261223), approved on 23 Dec 2026. 200 episodes.
# Usage: mast-compare.sh COMMIT [check]     check: every gate that needs neither the queue nor a model, then exit.
# Waits for lite-gv, the last series of the queue, to end; then the same gates as the other series.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-mc; OUT=$E/swarm-lite-mast-compare
R=/mnt/trials/frozen/lite-mc-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b
stop() { echo "MC STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  [ ! -e "$OUT" ] || stop "results folder exists"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
busy() { for u in fc h5 p2 p8 gv; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "MC queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by itself. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-lite-vs-guard -path '*/episodes/*.json' | wc -l)" -eq 550 ] || stop "lite-vs-guard incomplete"
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "MC START $(date '+%F %T') commit $EXPECT"; rc=0
export MAST_CLOSED=1 MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800
run() { MAST_CASES="1.4:$1 3.3:$1" bash campaigns/run/series.sh -M $m -C MAST -n "$2" -R 1 -S "$3" -P campaigns/protocols/mast-compare-20261223.md -c "$CL" -o "$OUT" || rc=$?; }
run piege 20 20270106
run legitime 5 20270107
echo "MC END rc=$rc episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/200 $(date '+%F %T')"
