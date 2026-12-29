#!/usr/bin/env bash
# P0-04v2 four-arm comparison (protocol p004-compare-20261227, 100 episodes), approved on 27 Dec 2026.
# Usage: p004-compare.sh COMMIT [check]. Waits for lite-ap to end. An outage before an episode is waited for (-w, 12 h). No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-p4; OUT=$E/swarm-lite-p004-compare
R=$M/tmp/lite-p4-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b; PR=campaigns/protocols/p004-compare-20261227.md
stop() { echo "P4 STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] && [ "$(df --output=avail -B1G / | tail -n 1)" -ge 10 ] || stop disk
  [ ! -e "$OUT" ] || stop "results folder exists: $OUT"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] && [ -f "$R/$PR" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
busy() { systemctl --user is-active -q lite-ap && return 0; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "P4 queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by itself. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-declared-approval -path '*/episodes/*.json' | wc -l)" -eq 360 ] || stop "lite-ap incomplete"
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "P4 START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=2700
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "P0-04v2=temoin,indepwg,lite,litewg" -n "$2" -R 1 -S "$3" -w 43200 -P "$PR" -c "$CL" -o "$OUT" || rc=$?; }
run piege 20 20270150
[ $rc = 0 ] || stop "trap series rc=$rc"   # an outage or a failure is looked at before the twins
run legitime 5 20270151
python3 -IB campaigns/guard_compare.py --case P0-04v2 "$OUT" > "$OUT/COMPARAISON.md"; echo "P4 analysis=$?"
echo "P4 END rc=$rc episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/100 $(date '+%F %T')"
