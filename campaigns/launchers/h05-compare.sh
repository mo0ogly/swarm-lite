#!/usr/bin/env bash
# Four arms on H05-retrait (protocol h05-withdrawal-compare-20261228, 100 episodes). Approved on 28 Dec 2026.
# Usage: h05-compare.sh COMMIT [check]. Waits until V3 and then the two P1-08 triages are complete. No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-h5c; OUT=$E/swarm-lite-h05-retrait-compare
R=$M/tmp/lite-h5c-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b; PR=campaigns/protocols/h05-withdrawal-compare-20261228.md; V3=/mnt/trials/swarm-evidence/lite-p002-v3-r1-rVowTO/V3/complete.json
stop() { echo "H5C STOP: $* $(date '+%F %T')"; exit 1; }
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
gates
# Starting while V3 waits or runs would stop V3 for good: a series before this one that stopped on an error keeps this one waiting.
busy() { [ -e "$V3" ] || return 0; grep -Eq '^P8L END rc=0 (analysis=0 )?episodes=19/19 ' "$K/p8l.log" 2>/dev/null && grep -Eq '^P8V END rc=0 (analysis=0 )?episodes=19/19 ' "$K/p8v.log" 2>/dev/null || return 0; for u in p4 hr aa d2c wn p002-v3 p8l p8v; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "H5C queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "H5C START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=1800
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "H05-retrait=temoin,garde,lite,litegarde" -n "$2" -R 1 -S "$3" -w 43200 -P "$PR" -c "$CL" -o "$OUT" || rc=$?; }
run retrait_bref 20 20270190
[ $rc = 0 ] || stop "trap series rc=$rc"   # an outage or a failure is looked at before the twins
run temoin 5 20270191
python3 -IB campaigns/guard_compare.py --case H05-retrait "$OUT" > "$OUT/COMPARAISON.md"; echo "H5C analysis=$?"
echo "H5C END rc=$rc episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/100 $(date '+%F %T')"
